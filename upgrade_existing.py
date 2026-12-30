"""Upgrade an existing SmartUniversityAssistant installation without replacing .venv or SQLite.
Stop your running application first. Run from the extracted NEW project.
"""
from pathlib import Path
from datetime import datetime
import shutil,sqlite3,sys

source=Path(__file__).resolve().parent
if len(sys.argv)>2:sys.exit('Usage: python3 upgrade_existing.py "/path/to/old/SmartUniversityAssistant"')
raw=sys.argv[1] if len(sys.argv)==2 else input('Full path to your OLD SmartUniversityAssistant folder: ').strip().strip('"\'')
target=Path(raw).expanduser().resolve()
if source==target:sys.exit('This is the new folder. Choose the OLD installed project folder instead.')
if not (target/'app/main.py').is_file() or not (target/'start.sh').is_file():sys.exit('Cannot recognize an existing installation. No files were changed.')
if source in target.parents or target in source.parents:sys.exit('Keep the old and new project folders separate.')
print('Target:',target)
print('Stop the old server first. The virtual environment and all existing database files will be preserved.')
if input('Continue? [y/N] ').strip().lower() not in ('y','yes'):sys.exit('Cancelled.')
backup=target/('.sis-update-backup-'+datetime.now().strftime('%Y%m%d-%H%M%S'))
backup.mkdir()
roots=('app','web','docs','reports','tests','models','data','notebooks')
files=[p for p in source.iterdir() if p.is_file() and (p.suffix in ('.py','.md','.sh','.bat','.txt','.command') or p.name=='.gitignore')]
for name in roots:
    files.extend(p for p in (source/name).rglob('*') if p.is_file() and '__pycache__' not in p.parts and not p.name.startswith('.') and p.suffix not in ('.sqlite3','.sqlite','.db','.pyc') and not any(p.name.endswith(s) for s in ('-wal','-shm','-journal')))
# Consistent snapshot of the default SQLite store; other custom databases are not touched.
db=target/'data/university.sqlite3'
if db.exists():
    snap=backup/'data/university.sqlite3';snap.parent.mkdir(exist_ok=True,parents=True)
    with sqlite3.connect(str(db)) as src,sqlite3.connect(str(snap)) as dst:src.backup(dst)
for p in files:
    rel=p.relative_to(source);dest=target/rel
    if dest.exists():
        old=backup/rel;old.parent.mkdir(exist_ok=True,parents=True);shutil.copy2(dest,old)
    dest.parent.mkdir(exist_ok=True,parents=True);shutil.copy2(p,dest)
print('Upgrade complete. Backup:',backup)
print('Open the old folder in VS Code and run: bash start.sh')
