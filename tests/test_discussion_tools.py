import unittest
from fastapi.testclient import TestClient
from app.discussion_app import app
class DiscussionTools(unittest.TestCase):
    def test_trace(self):
        r=TestClient(app).post('/api/live-trace',json={'text':'The AIE241 exam is not tomorrow.'});self.assertEqual(r.status_code,200);d=r.json();self.assertEqual(d['shape'][0],1);self.assertGreater(d['nonzero'],0);self.assertIn('not',d['preprocessing']['sentences'][0]['filtered_tokens'])
    def test_frozen_evidence(self):
        r=TestClient(app).get('/api/discussion-evidence');self.assertEqual(r.status_code,200);self.assertIn('classification',r.json())
    def test_current_audit(self):
        d=TestClient(app).get('/api/audit').json()
        self.assertEqual(d['challenge_announcements'],18)
        for v in d['classification'].values():
            self.assertEqual(len(v['predictions']),18)
            self.assertEqual(sum(r['expected']==r['actual'] for r in v['predictions']),v['correct'])
    def test_live_inference(self):
        from app.pipeline import process
        t='AIE323 midterm starts at noon on 11 May 2027 in Room 31.'
        e=process(t,'Pasted text','2027-05-03')['events'][0]
        self.assertEqual([e[k] for k in ('event_type','location','event_time')],['Exam','Room 31','12:00'])
