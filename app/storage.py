"""P1: persistent canonical records with SQLite."""
import sqlite3,json,uuid,datetime
from .config import DB
def connect():
    DB.parent.mkdir(parents=True,exist_ok=True)
    db=sqlite3.connect(DB,timeout=15)
    db.execute('CREATE TABLE IF NOT EXISTS announcements (id TEXT PRIMARY KEY, created_at TEXT NOT NULL, payload TEXT NOT NULL)')
    return db
def save(record):
    record['announcement_id']=record.get('announcement_id') or str(uuid.uuid4())
    record['created_at']=record.get('created_at') or datetime.datetime.now(datetime.timezone.utc).isoformat()
    with connect() as db:
        db.execute('INSERT INTO announcements VALUES (?,?,?) ON CONFLICT(id) DO UPDATE SET payload=excluded.payload',(record['announcement_id'],record['created_at'],json.dumps(record,ensure_ascii=False)))
    return record
def all_records():
    with connect() as db:return [json.loads(r[0]) for r in db.execute('SELECT payload FROM announcements ORDER BY created_at DESC')]
def get(id):
    with connect() as db:r=db.execute('SELECT payload FROM announcements WHERE id=?',(id,)).fetchone()
    return json.loads(r[0]) if r else None
def delete(id):
    with connect() as db:return db.execute('DELETE FROM announcements WHERE id=?',(id,)).rowcount>0
