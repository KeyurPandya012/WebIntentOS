"""Explicit fixture initialization/clone/reset with path and marker guards."""
import argparse,re
from common import *
from app.db.seed import validate_database
p=argparse.ArgumentParser();p.add_argument('action',choices=['init','clone','reset']);p.add_argument('--trial',default='example');args=p.parse_args()
assert re.fullmatch(r'[A-Za-z0-9_-]{1,40}',args.trial)
source=initialize();folder=TMP/('cli-'+args.trial);target=folder/'case.db'
if args.action!='init':
 assert target.resolve().is_relative_to(TMP.resolve()) and target.resolve()!=source.resolve()
 if args.action=='clone' and target.exists():raise SystemExit('Clone exists; use explicit reset for recognized fixture only')
 if args.action=='reset':
  if not target.is_file():raise SystemExit('No recognized fixture to reset')
  with sqlite3.connect(target) as db:assert db.execute("select value from demo_metadata where key='fixture_version'").fetchone()[0]==FIXTURE_VERSION
 folder.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,target)
else:target=source
engine=make_engine('sqlite:///'+target.as_posix())
with session_factory(engine)() as db:result=validate_database(db)
engine.dispose();print(json.dumps({'action':args.action,'isolated_path':str(target.relative_to(ROOT)),'validation':result}))
