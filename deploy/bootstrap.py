"""Guarded synthetic cloud bootstrap; never imports test fixtures or resets data."""
import argparse,json,os,secrets,sqlite3,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PUBLIC_PROFILE='task07-restricted-v1'
sys.path.insert(0,str(ROOT/'backend'))
from app.core.config import Settings

def configuration():
 # Resolve Render's actual assigned origin, never guess a service URL.
 if not os.environ.get('FRONTEND_ORIGIN','').strip() and os.environ.get('RENDER')=='true':
  from urllib.parse import urlsplit
  assigned=os.environ.get('RENDER_EXTERNAL_URL','')
  if urlsplit(assigned).hostname and urlsplit(assigned).hostname.endswith('.onrender.com'):
   os.environ['FRONTEND_ORIGIN']=assigned
 try:settings=Settings()
 except Exception:raise SystemExit('Production settings invalid; values withheld.') from None
 if settings.app_env!='production' or not settings.serve_frontend or not settings.cookie_secure:
  raise SystemExit('Cloud bootstrap requires production, built same-origin frontend and Secure cookies.')
 if os.environ.get('PUBLIC_DEMO_DEPLOYMENT')!='true':raise SystemExit('PUBLIC_DEMO_DEPLOYMENT=true must explicitly authorize the separate synthetic deployment.')
 raw_dir=Path(os.environ.get('PUBLIC_DATA_DIR',''))
 if not raw_dir.is_absolute() or raw_dir.is_symlink():raise SystemExit('PUBLIC_DATA_DIR must be an absolute non-symlink persistent mount.')
 data_dir=raw_dir.resolve();target=Path(settings.database_url.removeprefix('sqlite:///'))
 if not target.is_absolute() or target.is_symlink():raise SystemExit('Deployment database must be an absolute non-symlink file.')
 target=target.resolve()
 if target.parent!=data_dir or target.is_relative_to((ROOT/'data').resolve()):raise SystemExit('Database must be directly inside the explicit public data mount, outside owner data.')
 if os.environ.get('WEB_CONCURRENCY','1')!='1':raise SystemExit('Only one API worker/replica is supported for this SQLite deployment.')
 return settings,data_dir,target

def drop_container_privileges(data_dir):
 if os.name=='posix' and os.geteuid()==0:
  if data_dir!=Path('/var/data') or data_dir.is_symlink():raise SystemExit('Root bootstrap may initialize only /var/data.')
  data_dir.mkdir(exist_ok=True)
  os.chown(data_dir,10001,10001)  # Directory only, never recursive.
  os.setgroups([]);os.setgid(10001);os.setuid(10001)

def require_linux_mount(data_dir):
 if not sys.platform.startswith('linux'):return  # Local Windows checks do not claim a cloud mount.
 try:lines=Path('/proc/self/mountinfo').read_text().splitlines()
 except OSError:raise SystemExit('Cannot verify the persistent mount; refusing ephemeral database startup.') from None
 mounted=[]
 for line in lines:
  fields=line.split()
  if len(fields)>4:
   name=fields[4].replace('\\040',' ').replace('\\134','\\')
   mounted.append(Path(name).resolve())
 if data_dir not in mounted:raise SystemExit('PUBLIC_DATA_DIR is not an attached mount; provision persistent storage before starting.')

def initialize(settings,data_dir,target):
 from alembic import command
 from alembic.config import Config
 from sqlalchemy import select
 from app.auth.security import password_hasher
 from app.db.database import make_engine,session_factory
 from app.db.models import User,DemoMetadata
 from app.db.seed import ACCOUNTS,FIXTURE_VERSION,seed_database,validate_database,business_hash
 exists=target.exists()
 if exists:
  try:
   with sqlite3.connect(f'file:{target.as_posix()}?mode=ro',uri=True) as db:
    marker=db.execute("select value from demo_metadata where key='fixture_version'").fetchone()
    profile=db.execute("select value from demo_metadata where key='public_demo_profile'").fetchone()
   if marker!=(FIXTURE_VERSION,) or profile!=(PUBLIC_PROFILE,):raise ValueError()
  except (sqlite3.Error,ValueError):raise SystemExit('Existing unrecognized database preserved; initialization refused.') from None
 else:
  if os.environ.get('INITIALIZE_PUBLIC_DEMO')!='true':raise SystemExit('No deployment DB. Set INITIALIZE_PUBLIC_DEMO=true explicitly for the first synthetic initialization.')
  passwords={a:os.environ.get(k,'') for a,k in [('analyst.a','JUDGE_ANALYST_PASSWORD'),('ops.a','JUDGE_OPERATIONS_PASSWORD'),('support.a','JUDGE_SUPPORT_PASSWORD')]}
  if any(len(p)<12 for p in passwords.values()) or len(set(passwords.values()))!=3 or settings.session_secret.get_secret_value() in passwords.values():
   raise SystemExit('First initialization requires three distinct 12+ character judge passwords, separate from the signing secret; values withheld.')
 data_dir.mkdir(parents=True,exist_ok=True)
 config=Config(str(ROOT/'backend/alembic.ini'));config.attributes['database_url']=settings.database_url
 command.upgrade(config,'head')
 engine=make_engine(settings.database_url)
 try:
  with session_factory(engine).begin() as db:
   if not exists:
    seed_database(db,secrets.token_urlsafe(48));validate_database(db)
    db.add(DemoMetadata(key='public_demo_profile',value=PUBLIC_PROFILE))
    for account,role,name in ACCOUNTS:
     user=db.scalar(select(User).where(User.email==account+'@webintent.example'))
     # Support B remains active solely as the canonical assignment target.
     user.active=account in {'analyst.a','ops.a','support.a','support.b'}
     if account in passwords:user.password_hash=password_hasher.hash(passwords[account])
   # Preserve all existing writes/accounts/passwords on every subsequent restart.
   digest=business_hash(db)
 finally:engine.dispose()
 return {'mode':'public-synthetic-only','initialized':not exists,'existing_data_preserved':exists,'fixture_version':FIXTURE_VERSION,'business_hash':digest,'admin_enabled_on_initialization':False if not exists else None}

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--prepare-only',action='store_true');args=parser.parse_args()
 settings,data_dir,target=configuration();require_linux_mount(data_dir);drop_container_privileges(data_dir)
 try:result=initialize(settings,data_dir,target)
 except SystemExit:raise
 except Exception:raise SystemExit('Deployment migration/initialization failed; values withheld. Preserve the volume and inspect privately.') from None
 print(json.dumps(result),flush=True)
 if args.prepare_only:return
 try:port=int(os.environ.get('PORT','10000'));assert 1<=port<=65535
 except (ValueError,AssertionError):raise SystemExit('PORT must be an integer from 1 to 65535.') from None
 # The app uses an exact HTTPS Origin and Secure cookie; no arbitrary forwarded IPs trusted.
 os.execv(sys.executable,[sys.executable,'-m','uvicorn','app.main:create_app','--factory','--app-dir',str(ROOT/'backend'),'--host','0.0.0.0','--port',str(port),'--workers','1','--no-proxy-headers','--no-access-log'])
if __name__=='__main__':main()
