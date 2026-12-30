"""FastAPI application. Run: python -m uvicorn app.main:app --host 127.0.0.1 --port 8000"""
from pathlib import Path
from datetime import date,timedelta
from contextlib import asynccontextmanager
import json,os
from fastapi import FastAPI,HTTPException,Query
from fastapi.responses import FileResponse,Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel,Field
from .config import ROOT,REPORTS,INSTITUTION,TIMEZONE,COURSES,PROVISIONAL_COURSE_CODES
from .pipeline import process
from . import storage
from .temporal import conflicts,schedule_advisories,calendar_export
from . import sis
from .classification import keyword_search,classify,classify_transformer
from .semantic import semantic_search
from .preprocessing import nlp_model

class AnnouncementInput(BaseModel):
    text:str=Field(min_length=8,max_length=30000)
    source_type:str=Field(default='Pasted text',max_length=80)
    reference_date:date|None=None
    source_reference:str|None=Field(default=None,max_length=500)
class CompareInput(BaseModel):
    text:str=Field(min_length=3,max_length=5000)

def demo_data():
    today=date.today(); d=lambda n:(today+timedelta(days=n)).strftime('%d %B %Y')
    samples=[
      ('AIE241 (Natural Language Processing) midterm exam is scheduled for '+d(2)+' from 10:00 am to 12:00 pm. It will be held in Room B204. Submit the practice sheet by '+d(1)+' at 6 pm.','Email'),
      ('AIE323 (Data Mining) project assignment must be submitted by '+d(2)+' at 11 am. Upload the report to the LMS.','LMS'),
      ('CSE261 (Computer Network) revision lecture will take place on '+d(3)+' from 9:00 am to 10:30 am in Hall 2.','Website'),
      ('CSE251 (Operating System) seminar begins on '+d(4)+' at 2 pm in Room C103.','Email'),
      ('Course registration for CSE271 (Web Programming) opens on '+d(5)+' at 9 am. Enrollment closes by '+d(7)+' at 5 pm.','Website'),
      ('The CSE281 (Image Processing) tutorial has moved to Lab 3. It takes place tomorrow at 1 pm.','LMS'),
      ('CSE261 (Computer Network) midterm examination takes place on '+d(2)+' from 10:30 am to 11:30 am in Room N201.','Email'),
      ('CSE251 (Operating System) project report must be submitted by '+d(2)+' at 11 am.','LMS'),
      ('CSE271 (Web Programming) quiz is scheduled on '+d(2)+' from 10:15 am to 10:45 am in Lab W1.','LMS'),
      ('CSE281 (Image Processing) project submission is due by '+d(2)+'.','Email'),
      ('AIE323 (Data Mining) practical lecture takes place on '+d(3)+' from 10:40 am to 11:40 am in Lab D2.','Website')]
    for text,source in samples:
        r=process(text,source,today.isoformat(),'Demonstration sample (synthetic)')
        r['is_demo']=True; storage.save(r)

@asynccontextmanager
async def life(app):
    # Initialize once. An empty archive stays empty after deleting records.
    db=storage.connect()
    with db:
        db.execute('CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY,value TEXT)')
        first=db.execute("SELECT value FROM settings WHERE key='initialized'").fetchone()
        catalog=db.execute("SELECT value FROM settings WHERE key='demo_catalog'").fetchone()
        if not first:
            db.execute("INSERT INTO settings VALUES ('initialized','1')")
    db.close()
    sis.initialize()
    if not first and os.environ.get('SUA_SEED_DEMO','1')=='1':demo_data()
    elif first and (not catalog or catalog[0]!='student_courses_sis_v2'):
        previous=[r for r in storage.all_records() if r.get('is_demo') is True]
        if previous:
            for r in previous:storage.delete(r['announcement_id'])
            demo_data()
    with storage.connect() as db:db.execute("INSERT OR REPLACE INTO settings VALUES ('demo_catalog','student_courses_sis_v2')")
    yield
app=FastAPI(title='Smart University Assistant',version='2.0',lifespan=life)
app.include_router(sis.router)
app.mount('/assets',StaticFiles(directory=ROOT/'web'),name='assets')
@app.get('/')
def index():return FileResponse(ROOT/'web'/'index.html')
def build(body):
    return process(body.text,body.source_type,body.reference_date.isoformat() if body.reference_date else None,body.source_reference)
def course_matches(e,course):
    if not course:return True
    needle=course.casefold().strip()
    candidates=[e.get('course_code') or '',e.get('course_name') or '']
    for code,name in COURSES.items():
        if any(v.casefold()==code.casefold() or v.casefold()==name.casefold() for v in candidates):
            candidates += [code,name]
            break
    return any(needle in v.casefold() for v in candidates)

def refresh(records):
    records=sis.decorate_deadlines(records)
    personal=sis.planner_items(); manual=sis.planner_records(personal)
    all_rows=records+manual
    warnings=conflicts(all_rows); advisories=schedule_advisories(all_rows)
    acknowledged=sis.acknowledged_ids()
    for w in warnings+advisories:w['acknowledged']=w['id'] in acknowledged
    severity_order={'critical':0,'high':1,'advisory':2,'review':3}
    warnings.sort(key=lambda w:(w['acknowledged'],severity_order[w['severity']],w['date'],w['time'] or ''))
    for r in records:r['conflict_warnings']=[w for w in warnings if any(x['id']==r['announcement_id'] for x in w['refs'])]
    return {'records':records,'warnings':warnings,'advisories':advisories,'grades':sis.grades(any(r.get('is_demo') for r in records)),'planner':personal,'planner_records':manual,'institution':INSTITUTION,'timezone':TIMEZONE,'courses':[{'code':code,'name':name,'provisional':code in PROVISIONAL_COURSE_CODES} for code,name in COURSES.items()],'model_status':{'ner':bool(nlp_model()),'classifier':'TF-IDF + Logistic Regression','semantic':'all-MiniLM-L6-v2','transformer':'DistilBERT MNLI'}}
@app.get('/api/state')
def state():return refresh(storage.all_records())
@app.post('/api/analyze')
def analyze(body:AnnouncementInput):return build(body)
@app.post('/api/announcements',status_code=201)
def create(body:AnnouncementInput):return storage.save(build(body))
@app.get('/api/announcements/{id}')
def retrieve(id:str):
    r=storage.get(id)
    if not r:raise HTTPException(404,'Announcement not found')
    return r
@app.put('/api/announcements/{id}')
def update(id:str,body:AnnouncementInput):
    prev=storage.get(id)
    if not prev:raise HTTPException(404,'Announcement not found')
    r=build(body);r.update(announcement_id=id,created_at=prev['created_at'],is_demo=False)
    return storage.save(r)
@app.delete('/api/announcements/{id}')
def remove(id:str):
    if not storage.delete(id):raise HTTPException(404,'Announcement not found')
    return {'deleted':True}
@app.post('/api/demo')
def demo():
    if not storage.all_records():demo_data()
    else:raise HTTPException(409,'Demo can only be loaded into an empty archive')
    return state()
@app.get('/api/search')
def search(q:str='',mode:str='keyword',course:str=''):
    records=storage.all_records()
    if course:records=[r for r in records if any(course_matches(e,course) for e in r['events'])]
    if mode not in ('keyword','semantic'):raise HTTPException(400,'Invalid search mode')
    try:rows=(semantic_search if mode=='semantic' else keyword_search)(records,q)
    except Exception as ex:raise HTTPException(503,'Semantic model unavailable. Run setup_models.py with internet access, then restart.') from ex
    return {'results':[{'record':r,'score':round(v,4)} for r,v in rows],'mode':mode}
@app.get('/api/calendar')
def calendar(id:str|None=None,course:str=''):
    records=sis.decorate_deadlines(storage.all_records())+sis.planner_records(sis.planner_items())
    if id:records=[r for r in records if r['announcement_id']==id]
    if course:
        records=[{**r,'events':[e for e in r['events'] if course_matches(e,course)]} for r in records]
    return Response(calendar_export(records),media_type='text/calendar; charset=utf-8',headers={'Content-Disposition':'attachment; filename="university-schedule.ics"'})
@app.get('/api/evaluation')
def evaluation():
    p=REPORTS/'evaluation.json'
    if not p.exists():raise HTTPException(404,'Run python -m app.evaluate first.')
    return json.loads(p.read_text())
@app.post('/api/compare')
def compare(body:CompareInput):
    a=classify(body.text)
    try:b=classify_transformer(body.text)
    except Exception as ex:raise HTTPException(503,'Transformer unavailable; run setup_models.py.') from ex
    return {'logistic_regression':a,'transformer':b}
