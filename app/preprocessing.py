"""P1: text preservation, tokenization, normalization, stop words, POS."""
import re, unicodedata
from functools import lru_cache
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
from .config import NER_MODEL
PROTECTED={'before','by','after','until','not','no','never','next','last','today','tomorrow','at','from','to','on','between','due','am','pm'}
@lru_cache(maxsize=1)
def nlp_model():
    try:
        import spacy
        return spacy.load(NER_MODEL)
    except Exception:
        return None

def split_sentences(text):
    # Ignore periods after honorifics and inside email/URL tokens.
    safe=re.sub(r'\b(Dr|Prof|Mr|Ms|Mrs)\.',lambda m:m[0][:-1]+'•',text)
    parts=[]
    for m in re.finditer(r'[^\n]+',safe):
        start=m.start()
        for piece in re.split(r'(?<=[.!?])\s+(?=[A-Z0-9])',m.group()):
            loc=safe.find(piece,start); start=loc+len(piece)
            a=loc+len(piece)-len(piece.lstrip()); b=loc+len(piece.rstrip())
            if a<b: parts.append({'sentence_id':len(parts)+1,'text':text[a:b],'start':a,'end':b})
    return parts

def preprocess(text):
    sents=split_sentences(text)
    model=nlp_model()
    for s in sents:
        normalized=unicodedata.normalize('NFKC',s['text']).lower()
        if model:
            doc=model(s['text'])
            tokens=[{'text':t.text,'lemma':t.lemma_,'pos':t.pos_,'start':s['start']+t.idx,'end':s['start']+t.idx+len(t.text)} for t in doc if not t.is_space]
        else:
            tokens=[{'text':m[0],'lemma':m[0].lower(),'pos':None,'start':s['start']+m.start(),'end':s['start']+m.end()} for m in re.finditer(r"\w+(?:['’-]\w+)*|[^\w\s]",s['text'])]
        s.update(normalized=normalized,tokens=tokens,filtered_tokens=[t['lemma'] for t in tokens if t['text'].lower() not in ENGLISH_STOP_WORDS or t['text'].lower() in PROTECTED])
    return {'original_text':text,'sentences':sents,'normalized_text':' '.join(s['normalized'] for s in sents),'pos_model':NER_MODEL if model else 'Unavailable (install pretrained model)'}
