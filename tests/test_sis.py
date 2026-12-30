"""SIS regression and exact temporal overlap acceptance tests."""
import os,tempfile,unittest
from pathlib import Path
from fastapi.testclient import TestClient
from app.main import app
from app import storage
from app.temporal import conflicts,schedule_advisories

class SIS(unittest.TestCase):
    def setUp(self):
        self.old=storage.DB
        self.temp=tempfile.TemporaryDirectory()
        storage.DB=Path(self.temp.name)/'test.sqlite3'
        self.seed=os.environ.get('SUA_SEED_DEMO')
        os.environ['SUA_SEED_DEMO']='0'
        self.c=TestClient(app).__enter__()
    def tearDown(self):
        self.c.__exit__(None,None,None);storage.DB=self.old;self.temp.cleanup()
        if self.seed is None:os.environ.pop('SUA_SEED_DEMO',None)
        else:os.environ['SUA_SEED_DEMO']=self.seed
    def state(self):return self.c.get('/api/state').json()
    def create(self,title,day,start=None,end=None,kind='Event',code='AIE241',typ='Exam'):
        r=self.c.post('/api/sis/planner',json={'title':title,'course_code':code,'kind':kind,'event_type':typ,'day':day,'start_time':start,'end_time':end})
        self.assertEqual(r.status_code,201,r.text)
        return r.json()
    def test_grade_calculation_persistence_and_csv(self):
        g=self.state()['grades'][0]
        self.assertIsNone(g['current_percent']);self.assertEqual(g['remaining'],100)
        body={'midterm':9,'project':27,'final':None,'assignments':7,'quizzes':8,'assignment_max':8,'target':85}
        r=self.c.put('/api/sis/grades/AIE241',json=body)
        self.assertEqual(r.status_code,200,r.text)
        g=r.json();self.assertEqual(g['earned'],51);self.assertEqual(g['graded_possible'],60)
        self.assertEqual(g['current_percent'],85);self.assertEqual(g['remaining'],40)
        self.assertEqual(g['best_possible'],91);self.assertEqual(g['target_needed'],34)
        self.assertEqual(g['required_remaining_percent'],85);self.assertEqual(sum(g['component_max'].values()),100)
        self.assertFalse(g['is_demo']);self.assertIsNone(self.state()['grades'][1]['midterm'])
        body['final']=34
        self.assertEqual(self.c.put('/api/sis/grades/AIE241',json=body).json()['final_score'],85)
        with TestClient(app) as restarted:
            self.assertEqual(restarted.get('/api/sis/grades').json()['grades'][0]['final_score'],85)
        csv=self.c.get('/api/sis/report-card.csv')
        self.assertIn('Personal tracker',csv.text);self.assertIn('AIE241',csv.text)
        self.assertTrue(csv.headers['content-disposition'].endswith('.csv"'))
    def test_grade_validation_and_zero(self):
        for b in ({'midterm':11},{'project':31},{'final':41},{'assignments':11},{'quizzes':-1},{'assignment_max':21},{'assignment_max':15,'quizzes':6}):
            self.assertEqual(self.c.put('/api/sis/grades/AIE241',json=b).status_code,422,b)
        g=self.c.put('/api/sis/grades/AIE241',json={'midterm':0}).json()
        self.assertEqual(g['graded_possible'],10);self.assertEqual(g['current_percent'],0)
        self.assertIsNone(g['final_score'])
        self.assertIsNone(self.c.delete('/api/sis/grades/AIE241').json()['midterm'])
    def test_true_overlaps_and_non_overlaps(self):
        a=self.create('Exam A','2027-01-01','10:00','12:00')
        self.create('Same day but later','2027-01-01','12:00','13:00',code='AIE323')
        self.create('Same time different day','2027-01-02','10:00','12:00',code='AIE323')
        self.create('Unknown time','2027-01-01',code='CSE261')
        self.assertEqual(self.state()['warnings'],[])
        self.assertTrue(any(w['category']=='time-uncertain' for w in self.state()['advisories']))
        b=self.create('Overlapping exam','2027-01-01','11:30','11:45',code='CSE261')
        w=self.state()['warnings'];self.assertEqual(len(w),1);self.assertEqual(w[0]['minutes'],15);self.assertEqual(w[0]['category'],'exam-overlap')
        self.assertEqual(w[0]['date'],'2027-01-01');self.assertEqual(w[0]['time'],'11:30')
        self.c.put('/api/sis/acknowledge',json={'id':w[0]['id'],'acknowledged':True})
        self.assertTrue(self.state()['warnings'][0]['acknowledged'])
        self.c.patch('/api/sis/planner/'+b['id'],json={'completed':True})
        self.assertFalse(self.state()['warnings'])
        self.assertNotIn('Overlapping exam',self.c.get('/api/calendar').text)
    def test_deadline_point_collision(self):
        self.create('Lecture','2027-01-01','10:00','12:00',typ='Lecture')
        self.create('Submission A','2027-01-01','11:00',kind='Deadline',code='AIE323')
        self.create('Submission B','2027-01-01','11:00',kind='Deadline',code='CSE281')
        self.create('Submission later','2027-01-01','18:00',kind='Deadline',code='CSE261')
        w=self.state()['warnings'];self.assertEqual(len(w),3)
        self.assertEqual([x['category'] for x in w].count('simultaneous-deadlines'),1)
        self.assertEqual([x['category'] for x in w].count('deadline-during-event'),2)
        self.assertTrue(all(x['time']=='11:00' for x in w))
    def test_nlp_deadline_and_manual_event_integration(self):
        r=storage.save({'original_text':'AIE323 project due at 11am','events':[{'course_code':'AIE323','event_type':'Assignment','deadline_normalized':'2027-01-01','deadline_time':'11:00'}],'is_demo':False})
        self.create('Personal study','2027-01-01','10:00','12:00',typ='Study session')
        self.assertEqual(len(self.state()['warnings']),1)
        self.assertIn('AIE323',self.c.get('/api/calendar').text)
        a=self.c.put('/api/sis/deadline',json={'announcement_id':r['announcement_id'],'event_index':0,'completed':True})
        self.assertEqual(a.status_code,200,a.text)
        self.assertFalse(self.state()['warnings']);self.assertTrue(self.state()['records'][0]['events'][0]['deadline_completed'])
        self.assertNotIn('AIE323',self.c.get('/api/calendar').text)
        self.c.put('/api/sis/deadline',json={'announcement_id':r['announcement_id'],'event_index':0,'completed':False})
        self.assertEqual(len(self.state()['warnings']),1)
    def test_planner_validation_edit_delete(self):
        a=self.create('Study','2027-01-01','09:00','10:00',typ='Study session')
        bad={**a,'start_time':'11:00','end_time':'10:00'}
        self.assertEqual(self.c.put('/api/sis/planner/'+a['id'],json=bad).status_code,422)
        r=self.c.put('/api/sis/planner/'+a['id'],json={**a,'title':'Updated study'});self.assertEqual(r.status_code,200,r.text)
        self.assertIn('Updated study',self.c.get('/api/calendar').text)
        self.assertEqual(self.c.delete('/api/sis/planner/'+a['id']).status_code,200)
        self.assertEqual(self.state()['planner'],[])
if __name__=='__main__':unittest.main()
