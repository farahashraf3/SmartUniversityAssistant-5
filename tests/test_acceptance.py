"""Acceptance tests mapped to the supplied five-person plan. Run with unittest."""
import os,tempfile,unittest
from pathlib import Path
from fastapi.testclient import TestClient
from app.preprocessing import preprocess,nlp_model
from app.extraction import regex_fields,named_entities,course_for
from app.pipeline import process
from app.temporal import normalize_date,normalize_event,conflicts,calendar_export
from app.classification import classify,classify_transformer,keyword_search
from app.semantic import semantic_search
from app import storage
from app.main import app,course_matches
from app.config import COURSES,PROVISIONAL_COURSE_CODES
class Acceptance(unittest.TestCase):
    def test_student_catalog(self):
        expected={'AIE241':'Natural Language Processing','AIE323':'Data Mining','CSE261':'Computer Network','CSE251':'Operating System','CSE271':'Web Programming','CSE281':'Image Processing'}
        self.assertEqual(COURSES,expected)
        self.assertEqual(PROVISIONAL_COURSE_CODES,{'CSE251','CSE271'})
        for code,name in expected.items():
            self.assertEqual(course_for(code.lower()+' ('+name+') lecture'),(code,name))
            self.assertEqual(course_for(name+' '+code.lower()+' lecture'),(code,name))
            self.assertEqual(course_for(name+' tutorial'),(None,name))
            self.assertTrue(course_matches({'course_name':name},code))
            self.assertTrue(course_matches({'course_code':code},name))
    def test_demo_catalog_upgrade(self):
        old=storage.DB
        try:
            with tempfile.TemporaryDirectory() as folder:
                storage.DB=Path(folder)/'catalog.sqlite3'
                with storage.connect() as db:
                    db.execute('CREATE TABLE settings (key TEXT PRIMARY KEY,value TEXT)')
                    db.execute("INSERT INTO settings VALUES ('initialized','1')")
                user=storage.save({'original_text':'My own announcement','events':[],'is_demo':False})
                legacy=storage.save({'original_text':'Old demo announcement','events':[],'is_demo':True})
                with TestClient(app) as client:
                    st=client.get('/api/state').json()
                    self.assertEqual({c['code']:c['name'] for c in st['courses']},COURSES)
                    demo=[r for r in st['records'] if r.get('is_demo')]
                    self.assertEqual(len(demo),11)
                    self.assertEqual({(e['course_code'],e['course_name']) for r in demo for e in r['events']},set(COURSES.items()))
                    self.assertIsNotNone(storage.get(user['announcement_id']))
                    self.assertIsNone(storage.get(legacy['announcement_id']))
                    for code,name in COURSES.items():
                        self.assertTrue(client.get('/api/search',params={'course':name}).json()['results'])
                        self.assertIn(code,client.get('/api/calendar',params={'course':code}).text)
                with TestClient(app) as client:
                    self.assertEqual(len(client.get('/api/state').json()["records"]),12)
        finally:storage.DB=old
    def test_p1_preprocessing(self):
        text='The AIE241 exam is next Sunday. Do not submit late.'
        p=preprocess(text);self.assertEqual(p['original_text'],text);self.assertEqual(len(p['sentences']),2)
        self.assertTrue(any(t['pos'] for t in p['sentences'][0]['tokens']))
        self.assertIn('not',p['sentences'][1]['filtered_tokens'])
        self.assertEqual(p['sentences'][0]['normalized'], 'the aie241 exam is next sunday.')
    def test_p2_regex(self):
        s='AIE241 at 10:30 am; email student@example.edu; visit https://example.edu/info. Fee EGP 500.'
        f=regex_fields(s)
        self.assertEqual([v['text'] for v in f['course_codes']],['AIE241'])
        for k in ['times','emails','urls','fees']:self.assertEqual(len(f[k]),1,k)
        n=regex_fields('abc email at example dot edu; time sometime, fee waived, no code.')
        for k in ['course_codes','times','emails','urls','fees']:self.assertFalse(n[k],k)
    def test_p2_pretrained_ner(self):
        self.assertIsNotNone(nlp_model())
        e=named_entities('Professor Sarah Miller from Microsoft will visit Cairo on January 7, 2027.')
        for k in ['dates','locations','organizations','people']:self.assertTrue(e[k],k)
    def test_p2_linking(self):
        t='AIE241 (Natural Language Processing) final exam is on 29 December 2026 at 10 am. It will be held in Room A201. Submit the practice sheet by 28 December 2026 at 6 pm. AIE323 (Data Mining) lecture is on 30 December 2026 at 11 am in Lab 3.'
        result=process(t,publication_reference_date='2026-12-25')
        self.assertEqual(len(result['events']),2);a,b=result['events']
        self.assertEqual((a['course_code'],a['event_date_normalized'],a['deadline_normalized'],a['location']),('AIE241','2026-12-29','2026-12-28','Room A201'))
        self.assertEqual((b['course_code'],b['event_date_normalized'],b['location']),('AIE323','2026-12-30','Lab 3'))
        self.assertEqual(a['field_provenance']['location']['sentence_id'],2)
    def test_p3_classifier_and_baseline(self):
        s='The final exam starts on Monday.'
        self.assertEqual(classify(s)['label'],'Exam');self.assertIn('label',classify_transformer(s))
    def test_p4_temporal(self):
        self.assertEqual(normalize_date('next Sunday','2026-12-25'),'2026-12-27')
        self.assertIsNone(normalize_date('next Sunday',None))
        self.assertIsNone(normalize_date('12/12',None))
        self.assertEqual(normalize_date('12/12','2026-12-01'),'2026-12-12')
        e=normalize_event({'deadline_date_raw':'Friday','deadline_time_raw':'midnight','link_status':'linked'},'2026-12-25')
        self.assertEqual((e['deadline_normalized'],e['deadline_time']),('2026-12-26','00:00'))
        e=normalize_event({'event_date_raw':'next week','link_status':'linked'},'2026-12-25')
        self.assertEqual(e['event_date_range'],{'start':'2026-12-28','end':'2027-01-03'})
    def test_p4_conflicts_calendar(self):
        def make(id,start,end):
            return {'announcement_id':id,'original_text':'Example','events':[{'course_code':id,'event_type':'Exam','event_date_normalized':'2026-12-29','event_time':start,'event_end_time':end,'location':'Room A201'}]}
        a,b,c=make('AIE241','10:00','12:00'),make('AIE323','11:00','13:00'),make('CSE261','12:00','13:00')
        self.assertEqual(len(conflicts([a,b])),1);self.assertEqual(len(conflicts([a,c])),0)
        cal=calendar_export([a]);self.assertTrue(cal.startswith('BEGIN:VCALENDAR\r\n'));self.assertIn('LOCATION:Room A201',cal);self.assertIn('DTSTART:20261229T080000Z',cal);self.assertTrue(cal.endswith('END:VCALENDAR\r\n'))
    def test_p5_search(self):
        records=[{'announcement_id':'a','original_text':'The Computer Network final examination is on Monday.','events':[{'course_code':'CSE261','event_type':'Exam'}]},{'announcement_id':'b','original_text':'The cafeteria menu includes sandwiches.','events':[{'event_type':'General'}]}]
        self.assertEqual(keyword_search(records,'CSE261')[0][0]['announcement_id'],'a')
        self.assertEqual(semantic_search(records,'networking test assessment')[0][0]['announcement_id'],'a')
    def test_p1_p5_api_persistence(self):
        old=storage.DB
        try:
            with tempfile.TemporaryDirectory() as folder:
                storage.DB=Path(folder)/'test.sqlite3';os.environ['SUA_SEED_DEMO']='0'
                body={'text':'AIE241 (Natural Language Processing) exam is on 29 December 2026 at 10 am in Room B204.','source_type':'Email','reference_date':'2026-12-25'}
                with TestClient(app) as client:
                    self.assertEqual(client.get('/').status_code,200)
                    p=client.post('/api/analyze',json=body);self.assertEqual(p.status_code,200);self.assertEqual(len(client.get('/api/state').json()['records']),0)
                    r=client.post('/api/announcements',json=body);self.assertEqual(r.status_code,201);i=r.json()['announcement_id']
                with TestClient(app) as client:
                    self.assertEqual(client.get('/api/announcements/'+i).status_code,200)
                    self.assertEqual(len(client.get('/api/search?course=AIE241').json()['results']),1)
                    self.assertIn('BEGIN:VCALENDAR',client.get('/api/calendar').text)
                    body['text']='AIE241 exam is on 30 December 2026 at 10 am.'
                    self.assertEqual(client.put('/api/announcements/'+i,json=body).json()['events'][0]['event_date_normalized'],'2026-12-30')
                    self.assertEqual(client.delete('/api/announcements/'+i).status_code,200)
                    self.assertEqual(client.get('/api/announcements/'+i).status_code,404)
        finally:storage.DB=old;os.environ.pop('SUA_SEED_DEMO',None)
if __name__=='__main__':unittest.main()
