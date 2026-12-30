"""P3: train TF-IDF / LR, separate zero-shot Transformer comparator and search."""
import json
from functools import lru_cache
from sklearn.pipeline import make_pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics.pairwise import cosine_similarity
from .config import DATA, LABELS, TRANSFORMER_MODEL
DESCRIPTIONS={'Exam':'exam or quiz assessment','Assignment':'assignment submission or project deadline','Lecture':'lecture, seminar or class session','Room Change':'classroom or venue change','Registration':'course registration or enrollment','General':'general academic announcement'}
@lru_cache(maxsize=1)
def classifier():
    rows=json.loads((DATA/'train.json').read_text(encoding='utf8'))
    clf=make_pipeline(TfidfVectorizer(ngram_range=(1,2),sublinear_tf=True),LogisticRegression(max_iter=1000,C=5,class_weight='balanced',random_state=42))
    return clf.fit([r['text'] for r in rows],[r['label'] for r in rows])
def classify(text):
    clf=classifier()
    prob=clf.predict_proba([text])[0]
    i=prob.argmax()
    return {'label':str(clf.classes_[i]),'confidence':round(float(prob[i]),4),'method':'TF-IDF + Logistic Regression'}
@lru_cache(maxsize=1)
def transformer():
    from transformers import pipeline
    return pipeline('zero-shot-classification',model=TRANSFORMER_MODEL,device=-1)
def classify_transformer(text):
    p=transformer()(text,list(DESCRIPTIONS.values()),hypothesis_template='This announcement is about {}.')
    inv={v:k for k,v in DESCRIPTIONS.items()}
    return {'label':inv[p['labels'][0]],'confidence':round(float(p['scores'][0]),4),'method':TRANSFORMER_MODEL}
def document(record):
    return ' '.join([record.get('original_text','')]+[' '.join(str(e.get(k) or '') for k in ['course_name','course_code','event_type','location']) for e in record.get('events',[])])
def keyword_search(records,query):
    if not records: return []
    if not query.strip(): return [(r,1.) for r in records]
    tf=TfidfVectorizer(ngram_range=(1,2),sublinear_tf=True)
    try:
        mat=tf.fit_transform([document(r) for r in records]+[query])
    except ValueError:return []
    scores=cosine_similarity(mat[-1],mat[:-1])[0]
    return sorted([(r,float(s)) for r,s in zip(records,scores) if s>0],key=lambda a:-a[1])
