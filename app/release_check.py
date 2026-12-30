"""Small synthetic release checks. All four specified fields must agree."""
from .config import DATA, REPORTS
from .pipeline import process
from .frozen_extraction import extract
import json

def main():
    cases=json.loads((DATA/'release_cases.json').read_text())
    results={}
    for name,fn in [('previous',lambda t:extract(t,'2027-04-05')),('current',lambda t:process(t,'Pasted text','2027-04-05'))]:
        rows=[]
        for text,*target in cases:
            events=fn(text)['events']
            prefix='deadline' if target[0]=='Assignment' else 'event'
            actual=[[e.get(k) for k in ['event_type',('deadline_normalized' if prefix=='deadline' else 'event_date_normalized'),prefix+'_time','location']] for e in events]
            rows.append(dict(text=text,target=target,actual=actual,passed=actual==[target]))
        results[name]=dict(correct=sum(r['passed'] for r in rows),total=len(rows),cases=rows)
        print(name,results[name]['correct'],len(rows))
        for r in rows:
            if not r['passed']:print(r)
    (REPORTS/'release_check.json').write_text(json.dumps(results,indent=2))
if __name__=='__main__':main()
