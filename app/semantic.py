"""P5: true sentence embeddings (all-MiniLM-L6-v2); no keyword masquerade."""
from functools import lru_cache
import numpy as np
from .config import SEMANTIC_MODEL
from .classification import document
@lru_cache(maxsize=1)
def model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(SEMANTIC_MODEL,device='cpu')
def semantic_search(records,query):
    if not records:return []
    if not query.strip():return [(r,1.) for r in records]
    vectors=model().encode([document(r) for r in records]+[query],normalize_embeddings=True)
    scores=np.dot(vectors[:-1],vectors[-1])
    return sorted([(r,float(s)) for r,s in zip(records,scores) if s>0.12],key=lambda a:-a[1])
