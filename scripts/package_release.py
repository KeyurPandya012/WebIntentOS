"""Build private local source/runtime archives from committed release files."""
import hashlib,io,json,subprocess,sys,zipfile
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'backend'))
from app.core.config import Settings

def main():
 if subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True).strip():raise SystemExit('Commit/review release files first; packaging requires a clean tree.')
 revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
 data=subprocess.check_output(['git','archive','--format=zip','HEAD'],cwd=ROOT)
 folder=ROOT/'.tmp/task06-release';folder.mkdir(parents=True,exist_ok=True)
 source=folder/'WebIntentOS-source.zip';source.write_bytes(data)
 runtime=folder/'WebIntentOS-runtime.zip'
 allowed_prefixes=('backend/app/','backend/migrations/')
 allowed_files={'backend/alembic.ini','backend/requirements.lock.txt','backend/requirements.txt','.env.production.example','docs/DEPLOYMENT.md','docs/KNOWN_LIMITATIONS.md','docs/THIRD_PARTY_NOTICES.md','docs/RELEASE_ARCHITECTURE.md','submission/THIRD_PARTY_NOTICES.txt','submission/dependencies.json','submission/diagrams/architecture.svg','submission/diagrams/workflow.svg'}
 with zipfile.ZipFile(io.BytesIO(data)) as original,zipfile.ZipFile(runtime,'w',zipfile.ZIP_DEFLATED) as out:
  for name in original.namelist():
   if not name.endswith('/') and (name.startswith(allowed_prefixes) or name in allowed_files):out.writestr(name,original.read(name))
  for path in sorted((ROOT/'frontend/dist').rglob('*')):
   if path.is_file():out.write(path,path.relative_to(ROOT).as_posix())
  out.writestr('RELEASE_ORIGIN.json',json.dumps({'source_revision':revision,'application_source':'57364f1','status':'local runtime candidate; public deployment not performed'},indent=2))
 # Scan actual configured secrets without printing their values; no fixture controls in runtime.
 secrets=[Settings().session_secret.get_secret_value().encode()]
 demo=ROOT/'.tmp/task06-demo/local.json'
 if demo.exists():secrets.append(json.loads(demo.read_text())['session_secret'].encode())
 rows=[]
 for path in (source,runtime):
  with zipfile.ZipFile(path) as archive:
   names=archive.namelist()
   assert all(not (n=='.env' or n.endswith(('.db','.sqlite','.sqlite3','.pem','.key')) or '/node_modules/' in n or '/.venv/' in n or n.startswith(('.tmp/','data/','.git/'))) for n in names)
   for name in names:
    if not name.endswith('/'):
     content=archive.read(name);assert all(secret not in content for secret in secrets),'Configured secret found; archive rejected'
   if path==runtime:
    assert not any(n.startswith(('backend/tests/','benchmarks/','frontend/e2e/')) or 'browser_server' in n for n in names)
    assert 'frontend/dist/index.html' in names and 'backend/app/main.py' in names
    assert 'sourceMappingURL' not in archive.read(next(n for n in names if n.endswith('.js'))).decode('utf-8')
   rows.append({'path':path.relative_to(ROOT).as_posix(),'bytes':path.stat().st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'entries':len(names),'actual_configured_secrets_absent':True,'test_controls_excluded':path==runtime})
 result={'timestamp_utc':datetime.now(timezone.utc).isoformat(),'source_revision':revision,'application_source':'57364f1','status':'private local archives only; no upload or deployment','archives':rows,'source_policy':'Full committed reproducible source including clearly separated tests/benchmarks. Test-only synthetic credentials are fixture literals, not owner credentials.','runtime_policy':'Allowlisted application, migrations, built assets and notices; no tests, benchmark fault hooks, DB, local configuration or credentials.'}
 (ROOT/'submission/release-artifacts.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
 print('Built and scanned local source/runtime ZIPs; hashes and source revision exported. No secrets or databases included.')
if __name__=='__main__':main()
