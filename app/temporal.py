"""P4: conservative temporal resolution, conflict intervals, RFC5545 calendar."""
import re,hashlib,json
from datetime import date,datetime,time,timedelta,timezone
from zoneinfo import ZoneInfo
from .config import TIMEZONE
DAYS='Monday Tuesday Wednesday Thursday Friday Saturday Sunday'.split()
MONTHS='January February March April May June July August September October November December'.split()
DAY=r'(?:'+ '|'.join(DAYS)+r')'
MONTH=r'(?:'+ '|'.join(m+'|'+m[:3] for m in MONTHS)+r')'
DATE_PATTERN=rf'\b(?:\d{{4}}-\d{{2}}-\d{{2}}|\d{{1,2}}[/-]\d{{1,2}}(?:[/-]\d{{2,4}})?|\d{{1,2}}(?:st|nd|rd|th)?\s+{MONTH}(?:\s*,?\s*\d{{4}})?|{MONTH}\s+\d{{1,2}}(?:st|nd|rd|th)?(?:,?\s+\d{{4}})?|next\s+{DAY}|this\s+{DAY}|next\s+week|today|tomorrow|{DAY})\b'
TIME_UNIT=r'(?:\d{1,2}:\d{2}\s*(?:a\.?m\.?|p\.?m\.?)?|\d{1,2}\s*(?:a\.?m\.?|p\.?m\.?)|midnight|noon)'
TIME_PATTERN=rf'(?<![\w:]){TIME_UNIT}(?:\s*(?:–|—|-|to|until)\s*{TIME_UNIT})?(?![\w:])'
def normalize_date(raw,reference=None):
    if not raw:return None
    raw=raw.strip(); low=raw.lower()
    try:ref=date.fromisoformat(reference[:10]) if reference else None
    except (ValueError,TypeError):ref=None
    try:
        if re.fullmatch(r'\d{4}-\d\d-\d\d',raw):return date.fromisoformat(raw).isoformat()
        if re.fullmatch(r'\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?',raw):
            p=re.split('[/-]',raw); d,m=map(int,p[:2]); y=int(p[2]) if len(p)==3 else (ref.year if ref else None)
            if y is None or y<100:return None
            return date(y,m,d).isoformat()
        if low in ('today','tomorrow'):return (ref+timedelta(days=low=='tomorrow')).isoformat() if ref else None
        if low=='next week':return None # a week is an interval, not a single date
        for i,day in enumerate(DAYS):
            if low in (day.lower(),'next '+day.lower(),'this '+day.lower()):
                if not ref:return None
                delta=(i-ref.weekday())%7
                if low.startswith('next ') and delta==0:delta=7
                return (ref+timedelta(days=delta)).isoformat()
        from dateutil.parser import parse
        if not ref and not re.search(r'\b\d{4}\b',raw):return None
        return parse(raw,default=datetime.combine(ref or date(2000,1,1),time()),dayfirst=True).date().isoformat()
    except (ValueError,OverflowError):return None
def normalize_time(raw):
    if not raw:return None
    s=raw.strip().lower().replace('.','')
    if s=='midnight':return '00:00'
    if s=='noon':return '12:00'
    m=re.fullmatch(r'(\d{1,2})(?::(\d{2}))?\s*(am|pm)?',s)
    if not m:return None
    h=int(m[1]); minute=int(m[2] or 0); suffix=m[3]
    if suffix:
        if not 1<=h<=12:return None
        h=h%12+(12 if suffix=='pm' else 0)
    elif m[2] is None:return None
    return f'{h:02}:{minute:02}' if h<24 and minute<60 else None
def time_range(raw):
    if not raw:return None,None
    parts=re.split(r'\s*(?:–|—|-|\bto\b|\buntil\b)\s*',raw,maxsplit=1,flags=re.I)
    return normalize_time(parts[0]),normalize_time(parts[1]) if len(parts)>1 else None
def normalize_event(e,ref):
    e['event_date_normalized']=normalize_date(e.get('event_date_raw'),ref)
    e['event_date_range']=None
    if (e.get('event_date_raw') or '').lower()=='next week' and ref:
        d=date.fromisoformat(ref[:10]); start=d+timedelta(days=7-d.weekday())
        e['event_date_range']={'start':start.isoformat(),'end':(start+timedelta(days=6)).isoformat()}
    e['event_time'],e['event_end_time']=time_range(e.get('event_time_raw'))
    e['deadline_normalized']=normalize_date(e.get('deadline_date_raw'),ref)
    e['deadline_time']=normalize_time(e.get('deadline_time_raw'))
    if (e.get('deadline_time_raw') or '').lower()=='midnight' and e['deadline_normalized']:
        e['deadline_normalized']=(date.fromisoformat(e['deadline_normalized'])+timedelta(days=1)).isoformat()
        e['temporal_note']='Deadline midnight is interpreted as end of the named day (00:00 the following day). Review if the instructor meant otherwise.'
    e['deadline_date_range']=None
    if (e.get('deadline_date_raw') or '').lower()=='next week' and ref:
        d=date.fromisoformat(ref[:10]); start=d+timedelta(days=7-d.weekday()); e['deadline_date_range']={'start':start.isoformat(),'end':(start+timedelta(days=6)).isoformat()}
    if e.get('deadline_date_raw') and not e['deadline_normalized'] and not e['deadline_date_range']:e['link_status']='unresolved'
    if e.get('event_date_raw') and not e['event_date_normalized'] and not e['event_date_range']:e['link_status']='unresolved'
    if e.get('event_time_raw') and not e['event_time']:e['link_status']='unresolved'
    return e
def _title(e):
    label=e.get('event_title') or e.get('event_type','Event')
    return f"{e.get('course_code') or e.get('course_name') or 'Campus'} · {label}"

def commitments(records):
    """Dated commitments; no fabricated times. Completed deadlines are omitted."""
    out=[]
    for r in records:
        for i,e in enumerate(r['events']):
            base={'announcement_id':r['announcement_id'],'event_index':i,'title':_title(e),'course':e.get('course_code') or e.get('course_name'),'type':e.get('event_type'),'location':e.get('location'),'manual':bool(r.get('is_manual')),'text_key':' '.join((r.get('original_text') or '').casefold().split())}
            for kind,day,start,end in [('event',e.get('event_date_normalized'),e.get('event_time'),e.get('event_end_time')),('deadline',e.get('deadline_normalized'),e.get('deadline_time'),None)]:
                if kind=='deadline' and e.get('deadline_completed'):continue
                if not day:continue
                try:
                    date.fromisoformat(day)
                    a=datetime.fromisoformat(day+'T'+start) if start else None
                    b=datetime.fromisoformat(day+'T'+end) if a and end else a
                    if a and b<a:b+=timedelta(days=1)
                except (ValueError,TypeError):continue
                out.append({**base,'kind':kind,'day':day,'start':a,'end':b,'time':start})
    return out

def intervals(records):
    return [c for c in commitments(records) if c['start'] is not None]

def _same(a,b):
    return a['announcement_id']==b['announcement_id'] and a['event_index']==b['event_index'] and a['kind']==b['kind']

def _ref(a):
    return {'id':a['announcement_id'],'event_index':a['event_index'],'title':a['title'],'course':a['course'],'kind':a['kind'],'time':a['time'],'end':a['end'].strftime('%H:%M') if a['end'] and a['start']!=a['end'] else None,'location':a['location']}

def _alert(code,severity,title,day,when,message,suggestion,rows,minutes=None):
    key=json.dumps([code,day,when,sorted((a['announcement_id'],a['event_index'],a['kind'],a['day'],a['time'],a['end'].isoformat() if a['end'] else '') for a in rows)],sort_keys=True)
    return {'id':hashlib.sha256(key.encode()).hexdigest()[:24],'category':code,'severity':severity,'confirmed':severity in ('critical','high'),'title':title,'date':day,'time':when,'message':message,'suggestion':suggestion,'minutes':minutes,'refs':[_ref(a) for a in rows],'first':rows[0]['announcement_id'],'second':rows[1]['announcement_id'] if len(rows)>1 else rows[0]['announcement_id']}

def conflicts(records):
    """Confirmed interval/point collisions only; exact dates and times required."""
    rows=intervals(records); warnings=[]
    for i,a in enumerate(rows):
        for b in rows[i+1:]:
            if _same(a,b):continue
            x,y=a['start'],a['end']; u,v=b['start'],b['end']
            overlap=(x==u if x==y and u==v else u<=x<v if x==y else x<=u<y if u==v else max(x,u)<min(y,v))
            if not overlap:continue
            # Exact repeated NLP source text with identical extracted event details may be duplicate notices.
            # Retain a review advisory instead of claiming two independent sessions.
            if a['kind']==b['kind']=='event' and not (a['manual'] or b['manual']) and a['text_key'] and a['text_key']==b['text_key'] and a['course']==b['course'] and a['type']==b['type'] and a['location']==b['location'] and x==u and y==v:continue
            both_dead=a['kind']==b['kind']=='deadline'
            one_dead=a['kind']!=b['kind']
            exams=a['kind']==b['kind']=='event' and a['type'] in ('Exam','Quiz') and b['type'] in ('Exam','Quiz')
            code='simultaneous-deadlines' if both_dead else 'deadline-during-event' if one_dead else 'exam-overlap' if exams else 'event-overlap'
            severity='critical' if exams else 'high'
            msg={'simultaneous-deadlines':'Two submissions are due at exactly the same time.','deadline-during-event':'A deadline falls during a scheduled commitment.','exam-overlap':'Two assessments overlap in the timetable.','event-overlap':'Scheduled commitments overlap in time.'}[code]
            suggestion={'simultaneous-deadlines':'Plan submissions ahead of the due time.','deadline-during-event':'Submit earlier or contact the instructor if necessary.','exam-overlap':'Check both official notices and ask the academic office about the clash.','event-overlap':'Compare both original notices and confirm which commitment to attend.'}[code]
            when=max(x,u); mins=max(0,int((min(y,v)-when).total_seconds()/60))
            warnings.append(_alert(code,severity,a['title']+' / '+b['title'],when.date().isoformat(),when.strftime('%H:%M'),msg,suggestion,[a,b],mins))
    return warnings

def schedule_advisories(records):
    """Non-confirmed workload and information warnings; never presented as hard clashes."""
    rows=commitments(records); alerts=[]; groups={}
    for a in rows:groups.setdefault(a['day'],[]).append(a)
    for day,dayrows in groups.items():
        timed=[a for a in dayrows if a['start'] is not None]
        unknown=[a for a in dayrows if a['start'] is None]
        deadlines=[a for a in dayrows if a['kind']=='deadline']
        if len(dayrows)>=3:
            alerts.append(_alert('busy-day','advisory','Heavy academic workload',day,None,f'{len(dayrows)} dated commitments fall on this day.','Break work into earlier study and submission blocks.',dayrows))
        if len(deadlines)>=2:
            alerts.append(_alert('deadline-cluster','advisory','Multiple deadlines on one day',day,None,f'{len(deadlines)} submissions share a calendar date.','Finish at least one submission in advance.',deadlines))
        if unknown and len(dayrows)>1:
            alerts.append(_alert('time-uncertain','review','Unknown time needs confirmation',day,None,f'{len(unknown)} commitment(s) have a date but no confirmed time. An overlap cannot be verified.','Check the original notices for missing times.',unknown+[a for a in timed[:3]]))
        for i,a in enumerate(timed):
            for b in timed[i+1:]:
                if _same(a,b) or a['kind']!='event' or b['kind']!='event':continue
                x,y=a['start'],a['end'];u,v=b['start'],b['end']
                if not (a['manual'] or b['manual']) and a['text_key'] and a['text_key']==b['text_key'] and a['course']==b['course'] and a['type']==b['type'] and a['location']==b['location'] and x==u and y==v:
                    alerts.append(_alert('possible-duplicate','review','Possible duplicate event',day,x.strftime('%H:%M'),'Two records describe the same course, time and location. They may be duplicate notices.','Inspect the original texts before deleting or treating them as separate events.',[a,b]))
                    continue
                # Require an explicit end for short-transition warnings.
                first,second=sorted([a,b],key=lambda a:a['start'])
                if first['start']==first['end']:continue
                gap=int((second['start']-first['end']).total_seconds()/60)
                if 0<=gap<30:
                    alerts.append(_alert('short-transition','advisory','Tight transition between events',day,second['start'].strftime('%H:%M'),f'Only {gap} minute(s) between the end of one event and the next start. This is not an overlap.','Allow travel or preparation time if locations differ.',[first,second],gap))
    return alerts

def ics_escape(s):return str(s or '').replace('\\','\\\\').replace('\n','\\n').replace(';','\\;').replace(',','\\,')
def calendar_export(records):
    lines=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Smart University Assistant//EN','CALSCALE:GREGORIAN','METHOD:PUBLISH']
    for r in records:
        for i,e in enumerate(r['events']):
            for kind,day,start,end in [('Event',e.get('event_date_normalized'),e.get('event_time'),e.get('event_end_time')),('Deadline',e.get('deadline_normalized'),e.get('deadline_time'),None)]:
                if not day or (kind=='Deadline' and e.get('deadline_completed')):continue
                title=f"{e.get('course_code') or e.get('course_name') or 'Campus'} - {e.get('event_title') or e['event_type']} ({kind})"
                lines+=['BEGIN:VEVENT',f"UID:{r['announcement_id']}-{i}-{kind}@smart-university",f"DTSTAMP:{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}",'SUMMARY:'+ics_escape(title)]
                if start:
                    stamp=datetime.fromisoformat(day+'T'+start).replace(tzinfo=ZoneInfo(TIMEZONE)).astimezone(timezone.utc)
                    lines.append(f'DTSTART:{stamp:%Y%m%dT%H%M%SZ}')
                    if end:
                        dt=datetime.fromisoformat(day+'T'+end).replace(tzinfo=ZoneInfo(TIMEZONE))
                        if end<start:dt+=timedelta(days=1)
                        lines.append(f'DTEND:{dt.astimezone(timezone.utc):%Y%m%dT%H%M%SZ}')
                else:lines+=['DTSTART;VALUE=DATE:'+day.replace('-','')]
                if e.get('location'):lines.append('LOCATION:'+ics_escape(e['location']))
                lines+=['DESCRIPTION:'+ics_escape(r['original_text']),'END:VEVENT']
    # fold UTF-8 lines at 75 octets
    folded=[]
    for line in lines+['END:VCALENDAR']:
        chunk=''
        for c in line:
            if len((chunk+c).encode())>75:folded.append(chunk);chunk=' '
            chunk+=c
        folded.append(chunk)
    return '\r\n'.join(folded)+'\r\n'
