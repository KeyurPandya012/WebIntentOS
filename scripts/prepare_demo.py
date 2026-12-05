"""Create a separate recording fixture, with interactive passwords and no fault hooks."""
import getpass,json,secrets,sqlite3,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'backend'))
from alembic import command
from alembic.config import Config
from app.db.database import make_engine,session_factory
from app.db.seed import FIXTURE_VERSION,seed_database,validate_database

def main():
 folder=ROOT/'.tmp/task06-demo';folder.mkdir(parents=True,exist_ok=True)
 target=folder/'recording.db';config_file=folder/'local.json'
 if target.exists():
  if not config_file.exists():raise SystemExit('Recording DB exists without its configuration. Preserve it and inspect manually.')
  with sqlite3.connect(f'file:{target.as_posix()}?mode=ro',uri=True) as db:
   marker=db.execute("select value from demo_metadata where key='fixture_version'").fetchone()
   if marker!=(FIXTURE_VERSION,):raise SystemExit('Unrecognized recording database; left untouched.')
  print('Existing recording fixture preserved, including previous demonstration writes.')
  return
 if config_file.exists():raise SystemExit('Recording configuration already exists. Inspect the folder; no files replaced.')
 password=getpass.getpass('Set isolated recording password (12+ characters, all seven accounts): ')
 if len(password)<12 or password!=getpass.getpass('Confirm recording password: '):
  raise SystemExit('Passwords must match and contain at least 12 characters. Nothing initialized.')
 url='sqlite:///'+target.as_posix()
 config=Config(str(ROOT/'backend/alembic.ini'));config.attributes['database_url']=url
 command.upgrade(config,'head')
 engine=make_engine(url)
 try:
  with session_factory(engine).begin() as db:
   seed_database(db,password);result=validate_database(db)
 finally:engine.dispose()
 config_file.write_text(json.dumps({'database_url':url,'session_secret':secrets.token_urlsafe(48),'fixture_version':FIXTURE_VERSION},indent=2)+'\n',encoding='utf-8')
 print('Created isolated recording fixture in .tmp/task06-demo; no owner configuration or data changed.')
 print('Business fixture validation: '+result['integrity']+'. Password and secret never printed.')
if __name__=='__main__':main()
