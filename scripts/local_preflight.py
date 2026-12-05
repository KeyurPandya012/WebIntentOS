"""Read-only startup validation. Never prints settings, secret inputs or database URLs."""
import argparse,json,sqlite3,sys,time,urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'backend'))

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--wait',action='store_true');args=parser.parse_args()
 if args.wait:
  deadline=time.monotonic()+45
  urls=['http://localhost:8000/health','http://localhost:8000/ready','http://localhost:5173']
  while time.monotonic()<deadline:
   try:
    if all(urllib.request.urlopen(u,timeout=1).status==200 for u in urls):
     print('Backend health/readiness and frontend: HTTP 200.');return
   except (OSError,ValueError):pass
   time.sleep(.3)
  raise SystemExit('Startup health/readiness timed out. Inspect .tmp/native-launch logs; stop.ps1 stops only this launcher run.')
 try:
  from app.core.config import Settings
  settings=Settings()
 except Exception:
  raise SystemExit('Configuration validation failed. Review .env against .env.example; values withheld.') from None
 if settings.app_env not in ('development','test') or settings.frontend_origin!='http://localhost:5173' or settings.cookie_secure or settings.serve_frontend:
  raise SystemExit('Native two-service launcher requires development/test, localhost:5173, COOKIE_SECURE=false and SERVE_FRONTEND=false. Use deployment instructions for production.')
 target=Path(settings.database_url.removeprefix('sqlite:///')).resolve()
 if not target.is_file():raise SystemExit('Database missing. Run setup.ps1, then seed.ps1 for a NEW database. Existing data is never reset by the launcher.')
 try:
  with sqlite3.connect(f'file:{target.as_posix()}?mode=ro',uri=True) as db:
   if db.execute('select version_num from alembic_version').fetchone()!=('0002_engine',):raise ValueError()
   if db.execute('select count(*) from users where active=1').fetchone()[0]<1:raise ValueError()
 except sqlite3.Error:
  raise SystemExit('Database is unavailable or migration is missing; preserved without changes.') from None
 except ValueError:
  raise SystemExit('Migration 0002_engine and at least one active account are required. Run documented setup/seed steps.') from None
 print('Configuration, migrated database and active accounts validated without writes.')
if __name__=='__main__':main()
