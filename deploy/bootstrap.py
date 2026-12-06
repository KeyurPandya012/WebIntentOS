"""Guarded synthetic cloud bootstrap; never imports test fixtures or resets data."""
import argparse,json,os,secrets,sqlite3,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PUBLIC_PROFILE='task07-restricted-v1'
sys.path.insert(0,str(ROOT/'backend'))
from app.core.config import Settings
from pydantic import ValidationError
FREE_PROFILE='task07b-free-demo-v1'

def profile():
 value=os.environ.get('DEPLOYMENT_PROFILE','persistent')
 if value not in {'persistent','free-demo'}:raise SystemExit('DEPLOYMENT_PROFILE: expected persistent or free-demo; value withheld.')
 return value

def safe_settings_error(exc):
 fields=set()
 for error in exc.errors(include_input=False,include_context=False,include_url=False):
  if error['loc']:fields.add(str(error['loc'][0]).upper())
  else:
   message=error.get('msg','')
   mapping={'SESSION_SECRET':['SESSION_SECRET'],'SIMULATED_PAYMENTS_ONLY':['simulated payments'],'DATABASE_URL':['SQLite','persistent SQLite'],'FRONTEND_ORIGIN':['origin','HTTPS'],'COOKIE_SECURE':['Secure cookies'],'SERVE_FRONTEND':['frontend/dist']}
   for field,terms in mapping.items():
    if any(term in message for term in terms):fields.add(field)
 return 'Production settings invalid: '+', '.join(sorted(fields or {'PRODUCTION_CONFIGURATION'}))+'. Values withheld.'

def free_defaults():
 if profile()!='free-demo':return
 defaults={'APP_ENV':'production','COOKIE_SECURE':'true','SERVE_FRONTEND':'true','SIMULATED_PAYMENTS_ONLY':'true','PUBLIC_DEMO_DEPLOYMENT':'true','PUBLIC_DATA_DIR':'/tmp/webintentos-demo'}
 for key,value in defaults.items():os.environ.setdefault(key,value)
 os.environ.setdefault('DATABASE_URL','sqlite:///'+(Path(os.environ['PUBLIC_DATA_DIR'])/'webintentos.db').as_posix())

def runtime_credentials(data_dir):
 path=data_dir/'.runtime-secrets.json'
 if path.is_symlink():raise SystemExit('SESSION_SECRET: unsafe runtime secret file; value withheld.')
 if path.exists():
  try:
   value=json.loads(path.read_text(encoding='utf-8'))
   if value.get('profile')!=FREE_PROFILE:raise ValueError()
  except Exception:raise SystemExit('SESSION_SECRET: invalid private runtime secret file; values withheld.') from None
 else:
  value={'profile':FREE_PROFILE,'SESSION_SECRET':os.environ.get('SESSION_SECRET') or secrets.token_urlsafe(48),**{key:os.environ.get(key) or secrets.token_urlsafe(24) for key in ['JUDGE_ANALYST_PASSWORD','JUDGE_OPERATIONS_PASSWORD','JUDGE_SUPPORT_PASSWORD']}}
 if not isinstance(value.get('SESSION_SECRET'),str) or len(value['SESSION_SECRET'])<32:raise SystemExit('SESSION_SECRET: minimum 32 characters; value withheld.')
 passwords=[value.get(k) for k in ['JUDGE_ANALYST_PASSWORD','JUDGE_OPERATIONS_PASSWORD','JUDGE_SUPPORT_PASSWORD']]
 if any(not isinstance(p,str) or len(p)<12 for p in passwords) or len(set(passwords))!=3:raise SystemExit('Judge password fields: distinct values of 12+ characters required; values withheld.')
 if not path.exists():
  descriptor=os.open(path,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
  with os.fdopen(descriptor,'w',encoding='utf-8') as stream:json.dump(value,stream)
 for key in ['SESSION_SECRET','JUDGE_ANALYST_PASSWORD','JUDGE_OPERATIONS_PASSWORD','JUDGE_SUPPORT_PASSWORD']:
  if not os.environ.get(key):os.environ[key]=value[key]

def configuration():
 free_defaults()
 try:
  port=int(os.environ.get('PORT','10000'))
  if not 1<=port<=65535:raise ValueError()
 except ValueError:raise SystemExit('PORT: integer from 1 to 65535 required; value withheld.') from None
 # Resolve Render's actual assigned origin, never guess a service URL.
 if (profile()=='free-demo' or not os.environ.get('FRONTEND_ORIGIN','').strip()) and os.environ.get('RENDER')=='true':
  from urllib.parse import urlsplit
  assigned=os.environ.get('RENDER_EXTERNAL_URL','')
  if urlsplit(assigned).hostname and urlsplit(assigned).hostname.endswith('.onrender.com'):
   os.environ['FRONTEND_ORIGIN']=assigned.rstrip('/')
 # Validate the deployment path before creating any free-profile private file.
 if profile()=='free-demo':
  raw=Path(os.environ.get('PUBLIC_DATA_DIR',''))
  target=Path(os.environ.get('DATABASE_URL','').removeprefix('sqlite:///'))
  if not raw.is_absolute() or raw.is_symlink() or not target.is_absolute() or target.is_symlink() or target.resolve().parent!=raw.resolve() or target.resolve().is_relative_to((ROOT/'data').resolve()):
   raise SystemExit('PUBLIC_DATA_DIR / DATABASE_URL: unsafe isolated-demo path; values withheld.')
  if not os.environ.get('SESSION_SECRET') or any(not os.environ.get(k) for k in ['JUDGE_ANALYST_PASSWORD','JUDGE_OPERATIONS_PASSWORD','JUDGE_SUPPORT_PASSWORD']):
   drop_container_privileges(raw.resolve())
   raw.mkdir(parents=True,exist_ok=True,mode=0o700)
   runtime_credentials(raw)
 try:settings=Settings(_env_file=None)
 except ValidationError as exc:raise SystemExit(safe_settings_error(exc)) from None
 except Exception:raise SystemExit('Production configuration could not be loaded; values withheld.') from None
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
  allowed={Path('/var/data')} if profile()=='persistent' else {Path('/var/data'),Path('/tmp/webintentos-demo')}
  if data_dir not in allowed or data_dir.is_symlink():raise SystemExit('PUBLIC_DATA_DIR: root bootstrap path is not approved.')
  data_dir.mkdir(exist_ok=True)
  os.chown(data_dir,10001,10001)  # Directory only, never recursive.
  if profile()=='free-demo':os.chmod(data_dir,0o700)
  os.setgroups([]);os.setgid(10001);os.setuid(10001)

def require_linux_mount(data_dir):
 if profile()=='free-demo':return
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
    profile_record=db.execute("select value from demo_metadata where key='public_demo_profile'").fetchone()
   allowed_profiles={PUBLIC_PROFILE} if profile()=='persistent' else {PUBLIC_PROFILE,FREE_PROFILE}
   if marker!=(FIXTURE_VERSION,) or profile_record is None or profile_record[0] not in allowed_profiles:raise ValueError()
  except (sqlite3.Error,ValueError):raise SystemExit('Existing unrecognized database preserved; initialization refused.') from None
 else:
  if profile()=='persistent' and os.environ.get('INITIALIZE_PUBLIC_DEMO')!='true':raise SystemExit('INITIALIZE_PUBLIC_DEMO: first persistent initialization needs explicit true.')
  passwords={a:os.environ.get(k,'') for a,k in [('analyst.a','JUDGE_ANALYST_PASSWORD'),('ops.a','JUDGE_OPERATIONS_PASSWORD'),('support.a','JUDGE_SUPPORT_PASSWORD')]}
  if any(len(p)<12 for p in passwords.values()) or len(set(passwords.values()))!=3 or settings.session_secret.get_secret_value() in passwords.values():
   raise SystemExit('JUDGE_ANALYST_PASSWORD / JUDGE_OPERATIONS_PASSWORD / JUDGE_SUPPORT_PASSWORD: distinct 12+ character values separate from SESSION_SECRET required; values withheld.')
 data_dir.mkdir(parents=True,exist_ok=True)
 config=Config(str(ROOT/'backend/alembic.ini'));config.attributes['database_url']=settings.database_url
 command.upgrade(config,'head')
 engine=make_engine(settings.database_url)
 try:
  with session_factory(engine).begin() as db:
   if not exists:
    seed_database(db,secrets.token_urlsafe(48));validate_database(db)
    db.add(DemoMetadata(key='public_demo_profile',value=PUBLIC_PROFILE if profile()=='persistent' else FREE_PROFILE))
    for account,role,name in ACCOUNTS:
     user=db.scalar(select(User).where(User.email==account+'@webintent.example'))
     # Support B remains active solely as the canonical assignment target.
     user.active=account in {'analyst.a','ops.a','support.a','support.b'}
     if account in passwords:user.password_hash=password_hasher.hash(passwords[account])
   # Preserve all existing writes/accounts/passwords on every subsequent restart.
   digest=business_hash(db)
 finally:engine.dispose()
 return {'mode':'public-synthetic-only','storage_profile':profile(),'durability':'ephemeral database lifetime only' if profile()=='free-demo' else 'requires persistent mount','initialized':not exists,'existing_data_preserved':exists,'fixture_version':FIXTURE_VERSION,'business_hash':digest,'admin_enabled_on_initialization':False if not exists else None}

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
