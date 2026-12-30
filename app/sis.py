"""Optional SIS extension. Personal grade tracking, planner, and completion state.
The announcement pipeline remains independent and the official university SIS is not connected.
"""
from datetime import date, datetime, time, timezone
from pathlib import Path
import csv, hashlib, io, json, math, uuid
from typing import Literal
from pydantic import BaseModel, Field, model_validator
from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from . import storage
from .config import COURSES

router=APIRouter(prefix='/api/sis',tags=['Student workspace'])
SAMPLE_GRADES={
 'AIE241':[9,26,None,9,8], 'AIE323':[8,25,None,8,9],
 'CSE261':[7,24,None,8,7], 'CSE251':[9,None,None,10,8],
 'CSE271':[8,27,None,9,9], 'CSE281':[9,28,None,9,10],
}
GRADE_FIELDS=('midterm','project','final','assignments','quizzes')
def initialize():
    with storage.connect() as db:
        db.execute('CREATE TABLE IF NOT EXISTS sis_grades (course TEXT PRIMARY KEY,payload TEXT NOT NULL)')
        db.execute('CREATE TABLE IF NOT EXISTS sis_planner (id TEXT PRIMARY KEY,payload TEXT NOT NULL)')
        db.execute('CREATE TABLE IF NOT EXISTS sis_completion (id TEXT PRIMARY KEY,completed INTEGER NOT NULL)')
        db.execute('CREATE TABLE IF NOT EXISTS sis_acknowledged (id TEXT PRIMARY KEY)')
def default_grade(code,demo=False):
    scores=SAMPLE_GRADES.get(code) if demo else [None]*5
    return {'course_code':code,**dict(zip(GRADE_FIELDS,scores)), 'assignment_max':10.0,'target':85.0,'is_demo':demo}
def grade_summary(g):
    caps={'midterm':10,'project':30,'final':40,'assignments':g['assignment_max'],'quizzes':20-g['assignment_max']}
    earned=round(sum(float(g[k]) for k in GRADE_FIELDS if g.get(k) is not None),2)
    graded=round(sum(v for k,v in caps.items() if g.get(k) is not None or v==0),2)
    remaining=round(100-graded,2)
    need=round(max(0,g['target']-earned),2)
    feasible=need<=remaining+1e-8
    return {**g,'course_name':COURSES[g['course_code']],'component_max':caps,
            'earned':earned,'graded_possible':graded,'remaining':remaining,
            'current_percent':round(100*earned/graded,2) if graded else None,
            'best_possible':round(earned+remaining,2),'final_score':earned if remaining==0 else None,
            'target_needed':need,'target_feasible':feasible,
            'required_remaining_percent':round(need/remaining*100,2) if remaining>0 and feasible else None}

class GradeInput(BaseModel):
    midterm:float|None=None
    project:float|None=None
    final:float|None=None
    assignments:float|None=None
    quizzes:float|None=None
    assignment_max:float=Field(default=10,ge=0,le=20)
    target:float=Field(default=85,ge=0,le=100)
    @model_validator(mode='after')
    def valid(self):
        caps={'midterm':10,'project':30,'final':40,'assignments':self.assignment_max,'quizzes':20-self.assignment_max}
        for k,cap in caps.items():
            value=getattr(self,k)
            if value is not None and (not math.isfinite(value) or value<0 or value>cap+1e-9):
                raise ValueError(f'{k.capitalize()} must be between 0 and {cap:g}, or left blank.')
        if not math.isfinite(self.assignment_max) or not math.isfinite(self.target):raise ValueError('Use finite values.')
        return self

def grades(demo=False):
    with storage.connect() as db:
        found={c:json.loads(j) for c,j in db.execute('SELECT course,payload FROM sis_grades')}
    return [grade_summary(found.get(code) or default_grade(code,demo)) for code in COURSES]

def save_grade(code,payload):
    with storage.connect() as db:
        db.execute('INSERT INTO sis_grades VALUES (?,?) ON CONFLICT(course) DO UPDATE SET payload=excluded.payload',(code,json.dumps(payload,ensure_ascii=False)))
    return grade_summary(payload)

@router.get('/grades')
def get_grades():
    return {'grades':grades(any(r.get('is_demo') for r in storage.all_records()))}
@router.put('/grades/{code}')
def put_grade(code:str,body:GradeInput):
    if code not in COURSES:raise HTTPException(404,'Unknown course')
    return save_grade(code,{'course_code':code,**body.model_dump(),'is_demo':False})
@router.delete('/grades/{code}')
def clear_grade(code:str):
    if code not in COURSES:raise HTTPException(404,'Unknown course')
    return save_grade(code,default_grade(code,False))
@router.get('/report-card.csv')
def report_card():
    rows=grades(any(r.get('is_demo') for r in storage.all_records()))
    out=io.StringIO(); writer=csv.writer(out)
    writer.writerow(['Course code','Course','Source','Midterm /10','Project /30','Final /40','Assignments earned','Assignments maximum','Quizzes earned','Quizzes maximum','Earned /100','Graded points available','Current %','Remaining points','Final /100','Target /100'])
    for g in rows:writer.writerow([g['course_code'],g['course_name'],'Demonstration' if g['is_demo'] else 'Personal tracker',g['midterm'],g['project'],g['final'],g['assignments'],g['assignment_max'],g['quizzes'],20-g['assignment_max'],g['earned'],g['graded_possible'],g['current_percent'],g['remaining'],g['final_score'],g['target']])
    return Response('\ufeff'+out.getvalue(),media_type='text/csv; charset=utf-8',headers={'Content-Disposition':'attachment; filename="personal-grade-report.csv"'})

class PlannerInput(BaseModel):
    title:str=Field(min_length=1,max_length=180)
    course_code:str|None=None
    kind:Literal['Event','Deadline']='Event'
    event_type:Literal['Lecture','Exam','Assignment','Project','Quiz','Study session','Other']='Study session'
    day:date
    start_time:time|None=None
    end_time:time|None=None
    location:str=Field(default='',max_length=150)
    priority:Literal['Normal','High','Low']='Normal'
    completed:bool=False
    @model_validator(mode='after')
    def valid(self):
        if not self.title.strip():raise ValueError('Enter a title.')
        if self.course_code and self.course_code not in COURSES:raise ValueError('Unknown course.')
        if self.end_time and not self.start_time:raise ValueError('An end time requires a start time.')
        if self.kind=='Deadline' and self.end_time:raise ValueError('A deadline has a due time, not an end time.')
        if self.end_time and self.start_time and self.end_time<=self.start_time:raise ValueError('End time must be after start time on the selected day.')
        return self

def planner_items():
    with storage.connect() as db:
        return [json.loads(p[0]) for p in db.execute('SELECT payload FROM sis_planner')]
def planner_get(id):
    with storage.connect() as db:r=db.execute('SELECT payload FROM sis_planner WHERE id=?',(id,)).fetchone()
    return json.loads(r[0]) if r else None
def planner_store(body,id=None,previous=None):
    r=body.model_dump(mode='json');r['title']=r['title'].strip();r['id']=id or str(uuid.uuid4());r['created_at']=(previous or {}).get('created_at') or datetime.now(timezone.utc).isoformat()
    for key in ('start_time','end_time'):
        if r[key]:r[key]=r[key][:5]
    with storage.connect() as db:db.execute('INSERT INTO sis_planner VALUES (?,?) ON CONFLICT(id) DO UPDATE SET payload=excluded.payload',(r['id'],json.dumps(r,ensure_ascii=False)))
    return r
@router.get('/planner')
def get_planner():return {'items':planner_items()}
@router.post('/planner',status_code=201)
def create_planner(body:PlannerInput):return planner_store(body)
@router.put('/planner/{id}')
def edit_planner(id:str,body:PlannerInput):
    prev=planner_get(id)
    if not prev:raise HTTPException(404,'Planner item not found')
    return planner_store(body,id,prev)
class Toggle(BaseModel):
    completed:bool
@router.patch('/planner/{id}')
def toggle_planner(id:str,body:Toggle):
    prev=planner_get(id)
    if not prev:raise HTTPException(404,'Planner item not found')
    return planner_store(PlannerInput(**{**prev,'completed':body.completed}),id,prev)
@router.delete('/planner/{id}')
def delete_planner(id:str):
    with storage.connect() as db:n=db.execute('DELETE FROM sis_planner WHERE id=?',(id,)).rowcount
    if not n:raise HTTPException(404,'Planner item not found')
    return {'deleted':True}

def planner_records(items):
    """Convert personal planner items to canonical event schema for calendar and conflicts."""
    rows=[]
    for t in items:
        if t['completed']:continue
        is_deadline=t['kind']=='Deadline'
        event={'course_code':t['course_code'],'course_name':COURSES.get(t['course_code']),'event_type':t['event_type'],'event_title':t['title'],'location':t['location'] or None,'link_status':'linked',
               'event_date_normalized':None if is_deadline else t['day'],'event_time':None if is_deadline else t['start_time'],'event_end_time':None if is_deadline else t['end_time'],
               'deadline_normalized':t['day'] if is_deadline else None,'deadline_time':t['start_time'] if is_deadline else None}
        rows.append({'announcement_id':'planner:'+t['id'],'original_text':t['title'],'source_type':'Personal planner','is_manual':True,'planner_id':t['id'],'events':[event]})
    return rows

def deadline_key(record,event_index,e):
    # A changed deadline receives a new key, so completed work is not accidentally carried over.
    raw=json.dumps([record['announcement_id'],event_index,e.get('deadline_normalized'),e.get('deadline_time'),e.get('context')],ensure_ascii=False)
    return hashlib.sha256(raw.encode()).hexdigest()[:28]
def completion_ids():
    with storage.connect() as db:return {r[0] for r in db.execute('SELECT id FROM sis_completion WHERE completed=1')}
def decorate_deadlines(records):
    completed=completion_ids()
    for r in records:
        for i,e in enumerate(r['events']):
            if e.get('deadline_normalized'):
                key=deadline_key(r,i,e);e['deadline_key']=key;e['deadline_completed']=key in completed
    return records

class DeadlineInput(BaseModel):
    announcement_id:str
    event_index:int=Field(ge=0)
    completed:bool
@router.put('/deadline')
def toggle_deadline(body:DeadlineInput):
    r=storage.get(body.announcement_id)
    if not r or body.event_index>=len(r['events']):raise HTTPException(404,'Deadline not found')
    e=r['events'][body.event_index]
    if not e.get('deadline_normalized'):raise HTTPException(400,'Only normalized deadlines can be tracked.')
    key=deadline_key(r,body.event_index,e)
    with storage.connect() as db:db.execute('INSERT INTO sis_completion VALUES (?,?) ON CONFLICT(id) DO UPDATE SET completed=excluded.completed',(key,int(body.completed)))
    return {'deadline_key':key,'completed':body.completed}

def acknowledged_ids():
    with storage.connect() as db:return {r[0] for r in db.execute('SELECT id FROM sis_acknowledged')}
class AckInput(BaseModel):
    id:str=Field(min_length=8,max_length=100)
    acknowledged:bool
@router.put('/acknowledge')
def acknowledge(body:AckInput):
    with storage.connect() as db:
        if body.acknowledged:db.execute('INSERT OR IGNORE INTO sis_acknowledged VALUES (?)',(body.id,))
        else:db.execute('DELETE FROM sis_acknowledged WHERE id=?',(body.id,))
    return {'id':body.id,'acknowledged':body.acknowledged}
