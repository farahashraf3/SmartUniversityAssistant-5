"""Freeze-aware discussion evidence; never tunes deployed model on challenge outputs."""
import hashlib,json,unicodedata,re,datetime
from collections import Counter
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.metrics import accuracy_score,f1_score,classification_report
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression
from .config import DATA,REPORTS,LABELS
from .classification import classifier
from .preprocessing import preprocess,nlp_model
from .pipeline import process
from .extraction import extract
from .evaluate import FIELDS,values,score
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def norm(s):return ' '.join(unicodedata.normalize('NFKC',s).casefold().split())
def audit(reference,query):
    a=[norm(r['text']) for r in reference];b=[norm(r['text']) for r in query]
    v=TfidfVectorizer(analyzer='char',ngram_range=(3,5))
    mat=v.fit_transform(a+b);sim=cosine_similarity(mat[len(a):],mat[:len(a)])
    nearest=[{'test_id':r.get('id',str(i)), 'reference_id':reference[int(sim[i].argmax())].get('id',str(int(sim[i].argmax()))),'cosine':round(float(sim[i].max()),4)} for i,r in enumerate(query)]
    return {'exact_normalized_matches':sum(s in set(a) for s in b),'near_duplicate_threshold':.8,'near_duplicates':sum(x['cosine']>=.8 for x in nearest),'highest_similarity':max(x['cosine'] for x in nearest),'nearest_pairs':nearest}
def main():
    freeze=json.loads((DATA/'audit_lock.json').read_text())
    assert sha(DATA/'audit.json')==freeze['sha256'],'Challenge data changed after freeze.'
    assert sha(DATA/'train.json')==freeze['train_sha256'],'Training file changed.'
    assert sha(DATA/'heldout.json')==freeze['original_holdout_sha256'],'Development holdout changed.'
    from .config import ROOT
    for f,h in freeze['code_hashes'].items():assert sha(ROOT/'app'/f)==h,f'Frozen production code changed: {f}'
    assert nlp_model() is not None,'Real spaCy model required. Run setup_models.py.'
    train=json.loads((DATA/'train.json').read_text());old=json.loads((DATA/'heldout.json').read_text());rows=json.loads((DATA/'audit.json').read_text())
    X=[r['text'] for r in train];y=[r['label'] for r in train]
    single=[r for r in rows if len(r['events'])==1];texts=[r['text'] for r in single];gold=[r['events'][0]['event_type'] for r in single]
    deployed=classifier();uni=make_pipeline(TfidfVectorizer(ngram_range=(1,1),sublinear_tf=True),LogisticRegression(max_iter=1000,C=5,class_weight='balanced',random_state=42)).fit(X,y)
    majority=sorted(Counter(y).items(),key=lambda x:(-x[1],x[0]))[0][0]
    def evaluate(pred):
        pred=list(pred)
        return {'accuracy':float(accuracy_score(gold,pred)),'macro_f1':float(f1_score(gold,pred,labels=LABELS,average='macro',zero_division=0)),'correct':sum(a==b for a,b in zip(gold,pred)),'per_class':classification_report(gold,pred,labels=LABELS,output_dict=True,zero_division=0),'predictions':[{'id':r['id'],'text':r['text'],'expected':g,'actual':str(p),'correct':g==p} for r,g,p in zip(single,gold,pred)]}
    results={'majority':evaluate([majority]*len(single)),'unigram_lr':evaluate(uni.predict(texts)),'unigram_bigram_lr':evaluate(deployed.predict(texts))}
    extraction={}
    for mode in ['rules','model','hybrid']:
        counts={f:[0,0,0] for f in FIELDS};errors=[];all_preds=[]
        for r in rows:
            pred=extract(r['text'],r['reference_date'],mode=mode)['events'];all_preds.append({'id':r['id'],'expected':r['events'],'actual':[{k:e.get(k) for k in FIELDS} for e in pred]})
            for f in FIELDS:
                a,b=values(r['events'],f),values(pred,f);tp=sum((a&b).values());fp=sum((b-a).values());fn=sum((a-b).values())
                for i,v in enumerate([tp,fp,fn]):counts[f][i]+=v
                if fp or fn:errors.append({'id':r['id'],'field':f,'expected':[e.get(f) for e in r['events']],'actual':[e.get(f) for e in pred]})
        extraction[mode]={'metrics':{f:score(*c) for f,c in counts.items()},'micro':score(*[sum(c[i] for c in counts.values()) for i in range(3)]),'errors':errors,'predictions':all_preds}
    example=rows[0];prep=preprocess(example['text']);tf=deployed[0];v=tf.transform([example['text']]);idx=v.indices;names=tf.get_feature_names_out()
    features=sorted([{'feature':str(names[i]),'weight':round(float(w),4)} for i,w in zip(idx,v.data)],key=lambda a:-a['weight'])
    full=extract(example['text'],example['reference_date'])
    ev={k:full['events'][0].get(k) for k in FIELDS}
    output={'generated_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'freeze':freeze,'train_distribution':dict(Counter(y)),'challenge_distribution':dict(Counter(gold)),'real_university_examples':0,'challenge_announcements':len(rows),'challenge_events':sum(len(r['events']) for r in rows),'audit_train_vs_development':audit(train,old),'audit_train_vs_challenge':audit(train,rows),'audit_development_vs_challenge':audit(old,rows),'classification':results,'majority_tie_label':majority,'extraction':extraction,'example':{'id':example['id'],'text':example['text'],'reference_date':example['reference_date'],'expected':example['events'][0],'tokens':prep['sentences'][0]['tokens'],'normalized':prep['sentences'][0]['normalized'],'filtered_tokens':prep['sentences'][0]['filtered_tokens'],'vector_shape':list(v.shape),'nonzero':int(v.nnz),'top_features':features[:12],'classifier_label':str(deployed.predict([example['text']])[0]),'classifier_confidence':float(deployed.predict_proba([example['text']]).max()),'actual':ev,'provenance':full['events'][0].get('field_provenance')}}
    for name in ['discussion_holdout','release_cases']:
        prior=json.loads((DATA/(name+'.json')).read_text())
        if name=='release_cases':prior=[{'text':x[0]} for x in prior]
        output['audit_'+name]=audit(prior,rows)
    REPORTS.mkdir(exist_ok=True);(REPORTS/'audit_results.json').write_text(json.dumps(output,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps({'train_distribution':output['train_distribution'],'challenge_distribution':output['challenge_distribution'],'audits':[{k:v for k,v in output[a].items() if k!='nearest_pairs'} for a in ['audit_train_vs_development','audit_train_vs_challenge','audit_development_vs_challenge']],'classification':{k:{x:v[x] for x in ['accuracy','macro_f1','correct']} for k,v in results.items()},'extraction':{k:v['micro'] for k,v in extraction.items()},'example':output['example']},indent=2,ensure_ascii=False))
if __name__=='__main__':main()
