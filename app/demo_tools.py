"""Live evidence, separate from the frozen evaluation implementation."""
from .classification import classifier
from .preprocessing import preprocess

def trace(text):
    p=preprocess(text); c=classifier(); tf=c[0]; v=tf.transform([text]); names=tf.get_feature_names_out()
    return {'preprocessing':p,'shape':list(v.shape),'nonzero':int(v.nnz),'features':sorted([{'feature':str(names[i]),'weight':float(w)} for i,w in zip(v.indices,v.data)],key=lambda x:-x['weight'])[:20], 'prediction':str(c.predict([text])[0]),'probabilities':dict(zip(map(str,c.classes_),map(float,c.predict_proba([text])[0])))}
