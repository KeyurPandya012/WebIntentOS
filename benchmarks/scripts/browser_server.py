"""Local isolated HTTP benchmark server. This is never imported by app.main."""
import argparse,shutil
import uvicorn
from common import *
parser=argparse.ArgumentParser();parser.add_argument('--scenario',default='S01');parser.add_argument('--trial',required=True);args=parser.parse_args()
assert args.trial.replace('-','').replace('_','').isalnum()
folder=TMP/('browser-'+args.trial);folder.mkdir(parents=True,exist_ok=True);target=folder/'case.db'
# Each driver trial starts a new process. Refuse occupied ports in the driver;
# copy only a recognized isolated template, never overwrite the owner file.
assert target.resolve().is_relative_to(TMP.resolve())
shutil.copyfile(initialize(),target)
app=create_app(Settings(app_env='test',database_url='sqlite:///'+target.as_posix(),session_secret='Task05-isolated-browser-secret-32-characters',frontend_origin=ORIGIN))
if args.scenario=='S09':
 def transient(action,attempt):
  if action=='reports.export' and attempt==1:raise OSError('Task05 test fixture transient read')
 app.state.workflow_fault=transient
(TMP/'active-browser.json').write_text(json.dumps({'path':str(target),'scenario':args.scenario,'trial':args.trial,'environment':'test','pid':os.getpid()}),encoding='utf-8')
uvicorn.run(app,host='localhost',port=8000,access_log=False,log_level='error')

