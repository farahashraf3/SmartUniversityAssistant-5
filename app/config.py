from pathlib import Path
import os
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'
REPORTS=ROOT/'reports'
DB=Path(os.environ.get('SUA_DATABASE', DATA/'university.sqlite3'))
INSTITUTION=os.environ.get('SUA_INSTITUTION','Galala University')
TIMEZONE=os.environ.get('SUA_TIMEZONE','Africa/Cairo')
LABELS=['Exam','Assignment','Lecture','Room Change','Registration','General']
NER_MODEL='en_core_web_sm'
TRANSFORMER_MODEL='typeform/distilbert-base-uncased-mnli'
SEMANTIC_MODEL='sentence-transformers/all-MiniLM-L6-v2'

# Student course catalog. CSE251 and CSE271 are provisional demonstration codes.
COURSES={
    'AIE241':'Natural Language Processing',
    'AIE323':'Data Mining',
    'CSE261':'Computer Network',
    'CSE251':'Operating System',
    'CSE271':'Web Programming',
    'CSE281':'Image Processing',
}
PROVISIONAL_COURSE_CODES={'CSE251','CSE271'}
