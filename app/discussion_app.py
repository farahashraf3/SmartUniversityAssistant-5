"""Application entry point with live discussion evidence routes."""
import json
from .main import app, CompareInput
from .config import REPORTS
from .demo_tools import trace
@app.get('/api/discussion-evidence')
def discussion_evidence():
    return json.loads((REPORTS/'discussion_evidence.json').read_text())
@app.post('/api/live-trace')
def live_trace(body: CompareInput):
    return trace(body.text)

@app.get('/api/audit')
def audit_results():
    data=json.loads((REPORTS/'audit_results.json').read_text())
    path=REPORTS/'audit_transformer.json'
    if path.exists():
        data['classification']['zero_shot']=json.loads(path.read_text())
    return data
