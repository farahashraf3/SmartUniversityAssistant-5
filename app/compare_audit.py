"""Zero-shot comparison on the same locked inputs as the LR classifier."""
import json
from sklearn.metrics import f1_score,accuracy_score
from .config import REPORTS,DATA,LABELS,TRANSFORMER_MODEL
from .classification import classify_transformer
from .discussion_evidence import sha
def main():
    audit=json.loads((REPORTS/'audit_results.json').read_text())
    assert sha(DATA/'audit.json')==audit['freeze']['sha256']
    rows=json.loads((DATA/'audit.json').read_text())
    gold=[r['events'][0]['event_type'] for r in rows]
    pred=[classify_transformer(r['text'])['label'] for r in rows]
    stats=dict(model=TRANSFORMER_MODEL,accuracy=accuracy_score(gold,pred),macro_f1=f1_score(gold,pred,average='macro',labels=LABELS,zero_division=0),correct=sum(a==b for a,b in zip(gold,pred)),predictions=[dict(id=r['id'],expected=g,actual=p,text=r['text']) for r,g,p in zip(rows,gold,pred)])
    (REPORTS/'audit_transformer.json').write_text(json.dumps(stats,indent=2))
    print(stats['correct'],len(rows))
if __name__=='__main__':main()
