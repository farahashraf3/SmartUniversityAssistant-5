"""Authored synthetic text and hand-assigned labels; no real student data.
Train and held-out utterances are separate authored examples. Review with team before claiming real-world results.
"""
import json
from pathlib import Path
P=Path(__file__).parent
training={
'Exam':[
'The final examination takes place in the main hall.', 'Midterm exam will be held on Monday morning.', 'Quiz 2 is scheduled for next Thursday.', 'Students must attend the written test at noon.', 'A closed-book final exam is confirmed.', 'Examination seating plans have been published.', 'The oral assessment begins at nine.', 'Prepare for the practical exam in the laboratory.', 'The Image Processing quiz is postponed to next week.', 'The instructor announced the final assessment date.', 'A makeup examination will be available.', 'Computer Network midterm testing starts at 10 am.', 'The exam duration is two hours.', 'Bring your ID card to the exam hall.', 'A short graded quiz will cover chapter five.'],
'Assignment':[
'Submit your assignment before the end of the week.', 'The homework deadline is Friday midnight.', 'Project report submissions close tomorrow.', 'Upload your coursework to the learning portal.', 'The essay must be submitted by Sunday.', 'Assignment 4 is due at 5 pm.', 'The lab report should be uploaded online.', 'Turn in the final project before noon.', 'Students need to hand in their written work.', 'The programming task is due next Monday.', 'The submission deadline was extended.', 'Complete the case study and upload the report.', 'Submit your group presentation slides by Wednesday.', 'The term paper is due this month.', 'Homework submissions must include your name.'],
'Lecture':[
'The lecture begins at ten in the morning.', 'A tutorial will take place on campus.', 'Attend the seminar on data science.', 'The weekly class session is scheduled for Tuesday.', 'A guest lecture is planned for next week.', 'The workshop covers machine learning.', 'The instructor will teach the next chapter in class.', 'There is a revision lecture tomorrow.', 'The laboratory session starts at noon.', 'Students should attend the introductory lecture.', 'A practical tutorial takes place in the afternoon.', 'The optional seminar is open to all students.', 'The class will discuss the reading material.', 'Attend the course lecture on Monday.', 'The research methods workshop starts at 2 pm.'],
'Room Change':[
'The classroom has changed to the new venue.', 'The lecture is moved to Room B101.', 'Please note a room change for the class.', 'The venue has been relocated to another building.', 'The class will meet in a different room.', 'The new room is Hall 4, not Hall 2.', 'The session location has been changed.', 'Due to maintenance, the class is moved to Lab 3.', 'The tutorial venue change is effective tomorrow.', 'The lecture theatre has been reassigned.', 'Meet in the new classroom instead of the old one.', 'The examination venue has changed.', 'A room change is announced for this week.', 'The workshop has moved to Building C.', 'The seminar is relocated to the new auditorium.'],
'Registration':[
'Course registration opens next Sunday.', 'Enrollment for the new semester starts tomorrow.', 'Register for electives before the deadline.', 'Tuition fee payment is required for registration.', 'The add/drop period closes Friday.', 'Students can enroll in the summer course.', 'Registration forms must be completed online.', 'The enrollment window begins at 9 am.', 'Choose your courses through the registration portal.', 'Pay the registration fees before noon.', 'Academic advising for course enrollment begins.', 'Late registration is available this week.', 'The registration office will accept new applications.', 'The course selection deadline is approaching.', 'Enroll in the laboratory section by Tuesday.'],
'General':[
'The university library has updated its opening hours.', 'An announcement from student affairs is available.', 'The campus will observe a public holiday.', 'Please check your university email for information.', 'The dean welcomes students to the new semester.', 'Information about campus services is now available.', 'The cafeteria menu has been updated.', 'The administration has published a notice.', 'Student support services are available on campus.', 'The university website contains new information.', 'The library offers new resources for students.', 'Please review the academic policies.', 'Campus access guidelines have been revised.', 'The faculty office will be closed tomorrow.', 'Lost property can be collected from student services.']}
train=[{'id':f'train-{i:03}','text':t,'label':label} for i,(label,t) in enumerate([(l,t) for l,ts in training.items() for t in ts],1)]
def event(label,code=None,name=None,date=None,clock=None,location=None,deadline=None,dtime=None):
    return dict(event_type=label,course_code=code,course_name=name,event_date_normalized=date,event_time=clock,location=location,deadline_normalized=deadline,deadline_time=dtime)
ref='2026-12-25'
# Explicit ground truth, independently entered (not generated by extraction code).
rows=[
('AIE241 (Natural Language Processing) midterm exam is scheduled for 29 December 2026 at 10:00 am. It will take place in Room B204.',[event('Exam','AIE241','Natural Language Processing','2026-12-29','10:00','Room B204')]),
('CSE261 (Computer Network) quiz will take place next Sunday at 11 am in Hall 2.',[event('Exam','CSE261','Computer Network','2026-12-27','11:00','Hall 2')]),
('The final exam for CSE281 is on January 4, 2027 at 9:30 am in Room A101.',[event('Exam','CSE281',None,'2027-01-04','09:30','Room A101')]),
('AIE323 (Data Mining) assignment is due by 28 December 2026 at 5 pm.',[event('Assignment','AIE323','Data Mining',deadline='2026-12-28',dtime='17:00')]),
('CSE251 project report. Please submit it before 30/12/2026 at noon.',[event('Assignment','CSE251',deadline='2026-12-30',dtime='12:00')]),
('Submit the CSE271 homework by tomorrow at 8 pm.',[event('Assignment','CSE271',deadline='2026-12-26',dtime='20:00')]),
('AIE241 (Natural Language Processing) lecture will take place on 28 December 2026 at 10 am in Room C101.',[event('Lecture','AIE241','Natural Language Processing','2026-12-28','10:00','Room C101')]),
('CSE251 seminar begins next Sunday at 2 pm in Hall 4.',[event('Lecture','CSE251',None,'2026-12-27','14:00','Hall 4')]),
('CSE281 workshop is scheduled for 2027-01-06 at 13:30 in Lab 2.',[event('Lecture','CSE281',None,'2027-01-06','13:30','Lab 2')]),
('The AIE323 lecture has moved to Room D301 on 29 December 2026 at 9 am.',[event('Room Change','AIE323',None,'2026-12-29','09:00','Room D301')]),
('Room change for CSE261: the class will meet in Hall 5 tomorrow at 10 am.',[event('Room Change','CSE261',None,'2026-12-26','10:00','Hall 5')]),
('The CSE271 seminar is relocated to Building C on 2027-01-05.',[event('Room Change','CSE271',None,'2027-01-05',None,'Building C')]),
('Registration for AIE323 opens on 3 January 2027 at 9 am.',[event('Registration','AIE323',None,'2027-01-03','09:00')]),
('Enrollment closes by Friday midnight. Contact registration@galala.edu.eg for assistance.',[event('Registration',deadline='2026-12-26',dtime='00:00')]),
('Register for electives by 31 December 2026 at noon. The fee is EGP 500.',[event('Registration',deadline='2026-12-31',dtime='12:00')]),
('The student affairs office has issued updated campus guidelines.',[event('General')]),
('Dr. Mona Ali from Galala University announced that campus services are available.',[event('General')]),
('Library services are available online at https://example.org/library.',[event('General')]),
('AIE241 (Natural Language Processing) final exam is on 29 December 2026 at 10 am. It will be held in Room A201. Submit the practice sheet by 28 December 2026 at 6 pm. AIE323 (Data Mining) lecture is on 30 December 2026 at 11 am in Lab 3.',[event('Exam','AIE241','Natural Language Processing','2026-12-29','10:00','Room A201','2026-12-28','18:00'),event('Lecture','AIE323','Data Mining','2026-12-30','11:00','Lab 3')]),
('CSE281 examination is on 4 January 2027 at 9 am in Room P101; CSE261 tutorial takes place on 5 January 2027 at 11 am in Room M101.',[event('Exam','CSE281',None,'2027-01-04','09:00','Room P101'),event('Lecture','CSE261',None,'2027-01-05','11:00','Room M101')])
]
test=[{'id':f'test-{i:03}','text':t,'reference_date':ref,'events':ev} for i,(t,ev) in enumerate(rows,1)]
for name,data in [('train',train),('heldout',test)]: (P/(name+'.json')).write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
