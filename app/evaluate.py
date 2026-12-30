"""P2/P3: reproducible held-out extraction and classification evaluation."""
import argparse,json,os
from collections import Counter
from datetime import datetime,timezone
from sklearn.metrics import classification_report,accuracy_score
from .config import DATA,REPORTS,LABELS
from .extraction import extract
from .classification import classify,classify_transformer
from .preprocessing import nlp_model
FIELDS=['course_code','course_name','event_type','event_date_normalized','event_time','location','deadline_normalized','deadline_time']
def values(events,field):
    return Counter((i,str(e.get(field)).casefold().strip()) for i,e in enumerate(events) if e.get(field) is not None)
def score(tp,fp,fn):
    p=tp/(tp+fp) if tp+fp else 0
    r=tp/(tp+fn) if tp+fn else 0
    return {'precision':round(p,4),'recall':round(r,4),'f1':round(2*p*r/(p+r),4) if p+r else 0,'tp':tp,'fp':fp,'fn':fn}
def run(transformer=True):
    rows=json.loads((DATA/'heldout.json').read_text())
    report={'generated_at':datetime.now(timezone.utc).isoformat(),'dataset':'Authored synthetic, explicitly annotated held-out sample; not real university measurements.','train_count':len(json.loads((DATA/'train.json').read_text())),'heldout_count':len(rows),'heldout_events':sum(len(r['events']) for r in rows),'ner_available':bool(nlp_model()),'extraction':{},'classification':{}}
    for mode in ['rules','model','hybrid']:
        counts={f:[0,0,0] for f in FIELDS}; errors=[]
        for r in rows:
            pred=extract(r['text'],r['reference_date'],mode=mode)['events']
            for f in FIELDS:
                a,b=values(r['events'],f),values(pred,f)
                tp=sum((a&b).values());fp=sum((b-a).values());fn=sum((a-b).values())
                for i,v in enumerate([tp,fp,fn]):counts[f][i]+=v
                if fp or fn:errors.append({'id':r['id'],'field':f,'expected':[e.get(f) for e in r['events']],'actual':[e.get(f) for e in pred]})
        report['extraction'][mode]={'metrics':{f:score(*c) for f,c in counts.items()},'micro':score(*[sum(c[i] for c in counts.values()) for i in range(3)]),'errors':errors}
    # Classification task: compare both models on identical gold single-event announcements.
    samples=[r for r in rows if len(r['events'])==1]; labels=[r['events'][0]['event_type'] for r in samples]
    for name,fn in [('logistic_regression',classify),('transformer',classify_transformer)]:
        if name=='transformer' and not transformer:
            report['classification'][name]={'status':'not run'};continue
        try:
            preds=[fn(r['text'])['label'] for r in samples]
            report['classification'][name]={'status':'completed','accuracy':round(accuracy_score(labels,preds),4),'metrics':classification_report(labels,preds,labels=LABELS,output_dict=True,zero_division=0),'errors':[{'id':r['id'],'expected':y,'actual':p} for r,y,p in zip(samples,labels,preds) if y!=p]}
        except Exception as e:report['classification'][name]={'status':'unavailable','reason':str(e)}
    REPORTS.mkdir(exist_ok=True)
    (REPORTS/'evaluation.json').write_text(json.dumps(report,indent=2))
    print(json.dumps({'extraction':{k:v['micro'] for k,v in report['extraction'].items()},'classification':{k:{'status':v['status'],'accuracy':v.get('accuracy')} for k,v in report['classification'].items()}},indent=2))
    return report
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--skip-transformer',action='store_true');args=p.parse_args();run(not args.skip_transformer)
