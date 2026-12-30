import unittest
from app.pipeline import process
from app.temporal import conflicts,commitments
def parse(text):
    return process(text,'Pasted text','2027-03-08')['events'][0]
class Release(unittest.TestCase):
    def test_lecture(self):
        self.assertEqual(parse('CSE261 lecture next Sunday at 10 am in Hall 6.')['event_type'],'Lecture')
    def test_quiz(self):
        self.assertEqual(parse('CSE281 quiz on 18 February 2027 at 2 pm.')['event_type'],'Exam')
    def test_cancellation(self):
        e=parse('The AIE241 exam on 15 March 2027 has been cancelled.')
        self.assertEqual(e['event_type'],'Cancelled')
        self.assertFalse(commitments([dict(announcement_id='a',events=[e])]))
    def test_negative(self):
        self.assertEqual(parse('The AIE323 exam is not cancelled.')['event_type'],'Exam')
    def test_room(self):
        e=parse('CSE251 lecture tomorrow at 9 am in Room 12.')
        self.assertEqual((e['event_date_normalized'],e['location']),('2027-03-09','Room 12'))
    def test_closed_book(self):
        e=parse('The CSE281 assessment is a closed-book quiz at 2 pm on 18 February 2027 in Lab 8.')
        self.assertEqual((e['event_time'],e['event_date_normalized'],e['deadline_normalized']),('14:00','2027-02-18',None))
    def test_intervals(self):
        rows=[dict(announcement_id=str(i),events=[parse(t)]) for i,t in enumerate(['AIE241 exam on 15 March 2027 from 10:00 to 12:00 in Hall 4.','AIE323 lecture on 15 March 2027 from 11:30 to 13:00 in Room 202.'])]
        self.assertEqual([x['minutes'] for x in conflicts(rows)],[30])
