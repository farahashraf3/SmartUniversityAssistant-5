"""P2: regex + pretrained NER, provenance-aware event linking."""
import re
from concurrent.futures import ThreadPoolExecutor
from .preprocessing import preprocess,nlp_model
from .config import COURSES
from .classification import classify
from .temporal import DATE_PATTERN,TIME_PATTERN,normalize_event
# Registered course codes accept lowercase, uppercase, and optional space/hyphen.
_REGISTERED_CODE='|'.join(re.sub(r'(?=\d)',r'[ -]?',c,count=1) for c in COURSES)
CODE=rf'\b(?:(?i:{_REGISTERED_CODE})|(?!(?:EGP|USD|EUR)[ -]?\d)[A-Z]{{2,5}}[ -]?\d{{3,4}})\b'
EMAIL=r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b'
URL=r'https?://[^\s<>]+|\bwww\.[^\s<>]+'
FEE=r'(?:\b(?:EGP|USD|EUR)\s*\d+(?:[,.]\d+)*|\b\d+(?:[,.]\d+)*\s*(?:EGP|USD|EUR|pounds)\b|[$€]\s*\d+(?:[,.]\d+)*)'
LOCATION=r'\b(?:Room|Lab(?:oratory)?|Hall|Auditorium|Building|Lecture Theatre)\s+(?:[A-Z0-9][A-Za-z0-9-]*)(?:\s+(?:[A-Z][A-Za-z]+|\d+))?'
RULES={'Room Change':r'\b(?:room change|venue change|relocat\w*|moved to|new room)\b','Exam':r'\b(?:exam\w*|quiz\w*|midterm\w*|test)\b','Assignment':r'\b(?:assignment\w*|homework|project\w*|submission\w*|report|coursework)\b','Registration':r'\b(?:registr\w*|enrol\w*|add/drop|tuition|fees)\b','Lecture':r'\b(?:lecture\w*|seminar\w*|workshop\w*|tutorial\w*|class session|class)\b'}
DEADLINE=r'\b(?:due(?:\s+on)?|deadline(?:\s+(?:is|of))?|submit(?:\s+\w+){0,6}?\s+(?:by|before)|by|before|no later than|closes?(?:\s+on)?|until)\s*'
def rule_label(s):
    for label,p in RULES.items():
        if re.search(p,s,re.I):return label
    return 'General'
def spans(pattern,text,offset=0,flags=0):
    return [{'text':m[0].rstrip('.,;!?)'), 'start':offset+m.start(),'end':offset+m.start()+len(m[0].rstrip('.,;!?)'))} for m in re.finditer(pattern,text,flags)]
def regex_fields(text):
    return {k:spans(p,text,flags=re.I if k in ('times','dates') else 0) for k,p in [('course_codes',CODE),('times',TIME_PATTERN),('emails',EMAIL),('urls',URL),('fees',FEE),('dates',DATE_PATTERN),('locations',LOCATION)]}
def named_entities(text):
    entities={k:[] for k in ['dates','locations','organizations','people','times']}
    nlp=nlp_model()
    if not nlp:return entities
    labels={'DATE':'dates','LOC':'locations','GPE':'locations','FAC':'locations','ORG':'organizations','PERSON':'people','TIME':'times'}
    for ent in nlp(text).ents:
        if ent.label_ in labels:
            entities[labels[ent.label_]].append({'text':ent.text,'start':ent.start_char,'end':ent.end_char,'label':ent.label_})
    return entities

def course_for(s):
    m=re.search(CODE,s)
    if not m:
        known=list(COURSES.values())
        return None,next((k for k in known if re.search(r'\b'+re.escape(k)+r'\b',s,re.I)),None)
    code=m[0].replace(' ','').replace('-','').upper()
    # Parenthesized name on either side; course name explicitly paired with code.
    right=re.match(r'\s*\(([A-Za-z][A-Za-z &/\-]{2,60})\)',s[m.end():])
    if right:return code,right[1].strip()
    left=re.search(r'((?:[A-Z][A-Za-z&/-]*\s+){0,7}[A-Z][A-Za-z&/-]*)\s*\(\s*$',s[:m.start()])
    if left:return code,left[1].strip()
    name=COURSES.get(code)
    if name and re.search(r'\b'+re.escape(name)+r'\b',s,re.I):return code,name
    return code,None
def new_event(s,previous,candidate=None):
    code,name=course_for(s)
    prev=previous.get('course_code') if previous else None
    prev_name=previous.get('course_name') if previous else None
    if name and prev_name and name.casefold()!=prev_name.casefold():return True
    if code and prev and code!=prev:return True
    label=rule_label(s); label=(candidate['label'] if label=='General' and candidate and candidate.get('confidence',0)>0.65 else label); old=rule_label(' '.join(x['text'] for x in previous['segments'])) if previous else 'General'
    if previous and label not in ('General','Assignment') and old not in ('General',label) and (code or re.match(r'\s*(?:the|a|an)\s+(?:final\s+|midterm\s+)?(?:exam|quiz|lecture|seminar|tutorial|registration)',s,re.I)):return True
    if len(re.findall(CODE,s))>1:return True
    # Independent event introduction, not a continuation/deadline for previous event.
    return bool(previous and re.match(r'\s*(?:also,?\s+|separately,?\s+|another\s+|the\s+next\s+|in addition,?\s+)',s,re.I) and rule_label(s)!='General')

def link_segments(sentences):
    groups=[]
    for sentence in sentences:
        # Semicolon clauses can start another event with a new course code.
        parts=re.split(r'(?<=;)\s+|\s+(?=(?:and|while)\s+(?:the\s+)?[A-Z]{2,5}\s?\d{3,4}\b)',sentence['text'])
        offset=sentence['start']
        for p in parts:
            a=sentence['text'].find(p,max(0,offset-sentence['start']))+sentence['start'];offset=a+len(p)
            seg={**sentence,'text':p,'start':a,'end':a+len(p)}
            prev=groups[-1] if groups else None
            code,name=course_for(p)
            if not prev or new_event(p,prev,sentence.get('classifier_candidate')):
                groups.append({'course_code':code,'course_name':name,'segments':[seg]})
            else:
                prev['segments'].append(seg)
                if code and not prev['course_code']:prev['course_code']=code
                if name and not prev['course_name']:prev['course_name']=name
    return groups

def extract(text,reference=None,mode='hybrid'):
    prep=preprocess(text)
    # Independent extraction and classifier branches share the preprocessed sentence contract.
    with ThreadPoolExecutor(max_workers=2) as pool:
        extraction=pool.submit(lambda: (regex_fields(text),named_entities(text)))
        classification=pool.submit(lambda: [classify(s['text']) if mode!='rules' else {'label':rule_label(s['text']),'confidence':0,'method':'Rules'} for s in prep['sentences']])
        regex,ner=extraction.result()
        for sent,candidate in zip(prep['sentences'],classification.result()):sent['classifier_candidate']=candidate
    groups=link_segments(prep['sentences'])
    out=[]
    for group in groups:
        evidence={}; unresolved=[]
        e={'course_code':group['course_code'] if mode!='model' else None,'course_name':group['course_name'] if mode!='model' else None,
           'event_date_raw':None,'event_time_raw':None,'location':None,'deadline_raw':None,'deadline_date_raw':None,'deadline_time_raw':None,'link_status':'linked','field_provenance':evidence,'unresolved_fields':unresolved}
        context=' '.join(x['text'] for x in group['segments'])
        c=classify(context) if mode!='rules' else {'label':rule_label(context),'confidence':None,'method':'Rules'}
        # Explicit event cues override a conflicting statistical prediction.
        # Keep the original prediction available for inspection.
        cancelled=False
        if mode=='hybrid':
            explicit=rule_label(context)
            cancelled=bool(re.search(r'\bcancel(?:l?ed|lation)\b',context,re.I)) and not re.search(r"\b(?:not|never|isn't|wasn't)\s+(?:been\s+)?cancell?ed\b",context,re.I)
            if cancelled or (explicit in ('Exam','Lecture','Room Change') and explicit!=c['label']):
                e['model_prediction']=c
                c={'label':'Cancelled' if cancelled else explicit,'method':'Explicit wording + TF-IDF review','confidence':None}
        e.update(event_type=c['label'],classification=c,context=context)
        evidence['event_type']=[{'sentence_id':seg['sentence_id'],'start':seg['start'],'end':seg['end'],'text':seg['text'],'method':c['method']} for seg in group['segments']]
        def put(key,value,seg,method='regex',local=None,source_value=None):
            if not value:return
            if e.get(key) and e[key]!=value:
                if key in ('event_date_raw','event_time_raw','location','deadline_date_raw','deadline_time_raw'):
                    e['link_status']='unresolved';unresolved.append({'field':key,'candidates':[e[key],value]});e[key]=None
                    return
            if any(x['field']==key for x in unresolved):return
            e[key]=value
            source_value=source_value or value
            start=seg['start']+(local if local is not None else max(0,seg['text'].lower().find(source_value.lower())))
            evidence[key]={'sentence_id':seg['sentence_id'],'start':start,'end':start+len(source_value),'text':source_value,'method':method}
        for seg in group['segments']:
            s=seg['text']; off=seg['start']
            if mode!='model':
                code,name=course_for(s)
                if code:
                    cm=re.search(CODE,s);put('course_code',code,seg,local=cm.start(),source_value=cm[0])
                if name:put('course_name',name,seg)
            date_matches=spans(DATE_PATTERN,s,flags=re.I) if mode!='model' else []
            time_matches=spans(TIME_PATTERN,s,flags=re.I) if mode!='model' else []
            ner_slice={k:[v for v in vals if off<=v['start']<seg['end']] for k,vals in ner.items()}
            if mode!='rules':
                for key,matches in [('dates',date_matches),('times',time_matches)]:
                    for n in ner_slice[key]:
                        loc=n['start']-off
                        if mode=='hybrid' and any(loc < room.end() and n['end']-off > room.start() for room in re.finditer(LOCATION,s)):
                            continue
                        if not any(loc<m['end'] and n['end']-off>m['start'] for m in matches):
                            matches.append({'text':n['text'],'start':loc,'end':n['end']-off,'method':'NER'})
            deadlines=[m for m in re.finditer(DEADLINE,s,re.I) if not (m.end()<len(s) and s[m.end()-1].isalnum() and s[m.end()].isalnum())]
            # POS context helps reject a capitalized 'By' when the model marks it as a proper name.
            deadlines=[d for d in deadlines if not any(t.get('pos')=='PROPN' and t['start']==off+d.start() and t['text'].lower()=='by' for t in seg.get('tokens',[]))]
            # Assign each temporal candidate according to nearest preceding deadline cue,
            # keeping normal event times separate from deadline dates/times.
            for m in sorted(date_matches+time_matches,key=lambda x:x['start']):
                is_date=m in date_matches
                # NER can produce duration phrases; preserve but normalize conservatively.
                prev=[d for d in deadlines if d.start()<m['start']]
                cue=prev[-1] if prev else None
                between=s[cue.end():m['start']] if cue else ''
                due=bool(cue and len(between)<65 and not re.search(r'[;.]|\b(?:exam|lecture|starts?|takes place|scheduled)\b',between,re.I))
                if not due and e['event_type']=='Assignment' and re.search(r'\b(?:submit|submission|due|deadline)\b',s,re.I):due=True
                key=('deadline_' if due else 'event_')+('date_raw' if due and is_date else 'time_raw' if due else 'date_raw' if is_date else 'time_raw')
                put(key,m['text'],seg,m.get('method','regex'),m['start'])
                if due:
                    begin=cue.start() if cue else m['start']; raw=s[begin:m['end']].strip()
                    if not e['deadline_raw'] or len(raw)>len(e['deadline_raw']):put('deadline_raw',raw,seg,local=begin)
            locs=spans(LOCATION,s) if mode!='model' else []
            if not locs and mode!='rules':
                locs=[{'text':v['text'],'start':v['start']-off,'end':v['end']-off,'method':'NER'} for v in ner_slice['locations']]
            for l in locs:
                put('location',l['text'],seg,l.get('method','regex'),l['start'])
        if mode=='model':
            # model-only intentionally does not use course-code regex, providing a fair name/code ablation.
            pass
        if not any(e.get(k) for k in ['course_code','course_name','event_date_raw','event_time_raw','deadline_date_raw','location']) and len(groups)>1:e['link_status']='unresolved'
        if len(re.findall(CODE,context))>1 and len({c.replace(' ','').replace('-','').upper() for c in re.findall(CODE,context)})>1:
            e['link_status']='unresolved'; e['unresolved_fields'].append({'field':'course_code','candidates':re.findall(CODE,context)})
        normalize_event(e,reference)
        if cancelled:
            e['link_status']='unresolved'
            e['temporal_note']='Cancellation notice. Check earlier saved events and remove the matching booking manually.'
            for k in ('event_date_normalized','event_date_range','deadline_normalized','deadline_date_range'):
                e[k]=None
        out.append(e)
    return {'original_text':text,'sentences':prep['sentences'],'normalized_text':prep['normalized_text'],'pos_model':prep['pos_model'],'entities':ner,'regex_fields':regex,'events':out,'extraction_mode':mode,'link_status':'unresolved' if any(e['link_status']=='unresolved' for e in out) else 'linked'}
