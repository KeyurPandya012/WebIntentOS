"""Review current tracked files and historical blobs without printing secrets."""
import argparse,hashlib,json,re,subprocess,sys
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'backend'))
from app.core.config import Settings
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
def mask_authorized_public_cell(name,data):
 # Token patterns are checked against original bytes; only this cell is masked.
 if name!='README.md':return data
 policy_path=ROOT/'deploy/public-demo-credential-policy.json'
 if not policy_path.exists():return data
 policy=json.loads(policy_path.read_text())
 assert policy['path']=='README.md' and policy['account']=='analyst.a@webintent.example' and policy['role']=='analyst'
 assert policy['url']=='https://webintentos-klb6.onrender.com'
 pattern=rb'(?m)^\| Analyst \(recommended\) \| `analyst\.a@webintent\.example` \| `([A-Za-z0-9_-]{32})` \| [^\r\n]+\r?$'
 if len(list(re.finditer(pattern,data)))!=1:return data
 def replace(match):
  value=match.group(1)
  if hashlib.sha256(value).hexdigest()!=policy['password_sha256']:return match.group(0)
  return match.group(0).replace(b'`'+value+b'`',b'`AUTHORIZED_PUBLIC_ANALYST_PASSWORD`',1)
 return re.sub(pattern,replace,data)

def has_configured_secret(name,data,private_values,public_values):
 # Infrastructure/local/elevated values never receive a masking exception,
 # even if accidentally reused as a public demo password in future.
 return any(v in data for v in private_values) or any(v in mask_authorized_public_cell(name,data) for v in public_values)

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--output',default='deploy/evidence/repository-audit.json');args=parser.parse_args()
 names=git('ls-files','-z').decode().split('\0');names=[n for n in names if n]
 forbidden=[n for n in names if n=='.env' or n.endswith(('.db','.sqlite','.sqlite3','.key','.pem')) or n.startswith(('.aws/','.codex/','.agents/','.tmp/','data/')) or '/node_modules/' in n or '/.venv/' in n]
 assert not forbidden,'Private runtime paths are tracked; inspect names privately.'
 values=[Settings().session_secret.get_secret_value().encode()];public_values=[]
 p=ROOT/'.tmp/task06-demo/local.json'
 if p.exists():values.append(json.loads(p.read_text())['session_secret'].encode())
 judge=ROOT/'.tmp/task07b-private/judge-access.json'
 if judge.exists():
  private=json.loads(judge.read_text());values.append(private['SESSION_SECRET'].encode())
  for email,account in private['accounts'].items():
   (public_values if email=='analyst.a@webintent.example' else values).append(account['password'].encode())
 patterns=[re.compile(rb'sk-proj-[A-Za-z0-9_-]{20,}'),re.compile(rb'ghp_[A-Za-z0-9]{30,}'),re.compile(rb'AKIA[0-9A-Z]{16}'),re.compile(rb'-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----')]
 objects={line.split(' ',1)[0]:line.split(' ',1)[1] for line in git('rev-list','--objects','--all').decode().splitlines() if ' ' in line}
 historical_private=[n for n in objects.values() if n=='.env' or n.endswith(('.db','.sqlite','.sqlite3','.pem','.key')) or n.startswith(('.aws/','.codex/','.agents/','.tmp/','data/'))]
 assert not historical_private,'Historical private runtime paths found; review before publication.'
 process=subprocess.Popen(['git','cat-file','--batch'],cwd=ROOT,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
 scanned=0;findings=[];large=[]
 try:
  for oid,name in objects.items():
   process.stdin.write((oid+'\n').encode());process.stdin.flush()
   header=process.stdout.readline().decode().strip().split()
   if len(header)!=3:raise RuntimeError('Git object inspection failed')
   kind,size=header[1],int(header[2]);data=process.stdout.read(size);assert len(data)==size;assert process.stdout.read(1)==b'\n'
   if kind!='blob':continue
   if size>=5*1024*1024:large.append({'path':name,'bytes':size,'object':oid})
   if Path(name).suffix.lower() in {'.png','.jpg','.jpeg','.zip','.pdf'}:continue
   scanned+=1
   if has_configured_secret(name,data,values,public_values) or any(pattern.search(data) for pattern in patterns):findings.append({'path':name,'object':oid})
 finally:process.stdin.close();process.wait(timeout=10)
 # Scan the current worktree too, including staged/modified files absent from HEAD.
 new=git('ls-files','--others','--exclude-standard','-z').decode().split('\0')
 current_scanned=0
 for name in set(names+new):
  p=ROOT/name
  if not name or not p.is_file() or p.suffix.lower() in {'.png','.jpg','.jpeg'}:continue
  data=p.read_bytes()
  current_scanned+=1
  if has_configured_secret(name,data,values,public_values) or any(pattern.search(data) for pattern in patterns):findings.append({'path':name,'object':'untracked'})
 assert not findings,'Potential secret patterns found; inspect locally without printing values.'
 largest=sorted(({'path':n,'bytes':(ROOT/n).stat().st_size} for n in names if (ROOT/n).is_file()),key=lambda r:r['bytes'],reverse=True)[:10]
 result={'timestamp_utc':datetime.now(timezone.utc).isoformat(),'tracked_files':len(names),'current_text_files_scanned':current_scanned,'historical_text_blobs_scanned':scanned,'configured_secret_and_token_pattern_findings':0,'tracked_private_paths':forbidden,'historical_private_paths':historical_private,'largest_current_files':largest,'historical_blobs_at_least_5MiB':large,'limitations':'Pattern/actual configured-secret scan, not proof against every possible unknown credential. Synthetic fixture-only test literals remain explicitly separated. Historical baseline path strings are provenance, not uploaded DBs.','git_remotes_configured':bool(git('remote').strip()),'publication':'not pushed; destination approval required'}
 result['authorized_public_credential_exception']='Only the exact Analyst README table cell matching deploy/public-demo-credential-policy.json; no token-pattern exception.'
 dest=ROOT/args.output;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
 print(f'Reviewed {len(names)} tracked paths and {scanned} historical text blobs; no unapproved configured secrets/token patterns/private runtime paths found. No push performed.')
if __name__=='__main__':main()
