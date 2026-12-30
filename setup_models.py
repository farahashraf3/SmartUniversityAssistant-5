"""Install and smoke-test pretrained NLP components. Run once online for HF models."""
import subprocess,sys,os
from pathlib import Path
os.environ.setdefault('HF_HUB_DISABLE_XET','1')
from app.preprocessing import nlp_model
if nlp_model() is None:
    wheel='en_core_web_sm-3.8.0-py3-none-any.whl'
    candidates=[Path(os.environ['SUA_SPACY_WHEEL']).expanduser()] if os.environ.get('SUA_SPACY_WHEEL') else []
    candidates.extend([Path(__file__).resolve().parent/'models'/wheel,Path.home()/'Downloads'/wheel])
    local=next((p for p in candidates if p.is_file()),None)
    source=str(local) if local else 'https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/'+wheel
    subprocess.check_call([sys.executable,'-m','pip','install','--no-cache-dir',source])
    nlp_model.cache_clear()
assert nlp_model() is not None
print('spaCy POS + NER ready')
from app.semantic import model
print('Sentence embedding dimensions:',model().encode(['university announcement']).shape[-1])
from app.classification import classify_transformer
print('Transformer:',classify_transformer('The final examination is scheduled on Monday.'))
