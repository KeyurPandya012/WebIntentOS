"""Check release links, evidence, frozen files and actual configured-secret exclusion."""
import argparse,hashlib,json,re,subprocess,sys,xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'backend'))
from app.core.config import Settings

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--allow-unpackaged',action='store_true');args=parser.parse_args()
 docs=[ROOT/'README.md']+list((ROOT/'submission').glob('*.md'))+[ROOT/'docs'/n for n in ['TASK_06_COMPLETION_REPORT.md','PRESENTATION_CONTENT.md','DEMO_VIDEO_SCRIPT.md','DEMO_RUNBOOK.md','QUICK_DEMO_COMMANDS.md','HACKATHON_SUBMISSION.md','DEPLOYMENT.md','RELEASE_ARCHITECTURE.md','KNOWN_LIMITATIONS.md','THIRD_PARTY_NOTICES.md','AI_USE_DISCLOSURE.md']]
 for path in docs:
  body=path.read_text(encoding='utf-8-sig')
  for target in re.findall(r'\]\(([^)]+)\)',body):
   if target.startswith(('https:','http:','#','mailto:')):continue
   dest=(path.parent/target.split('#')[0]).resolve()
   if args.allow_unpackaged and dest==ROOT/'submission/release-artifacts.json':continue
   assert dest.exists(),str(path.relative_to(ROOT))+': '+target
 report=(ROOT/'docs/TASK_06_COMPLETION_REPORT.md').read_text(encoding='utf-8')
 assert len(re.findall(r'^## \d+\.',report,re.M))==19
 outline=(ROOT/'docs/PRESENTATION_CONTENT.md').read_text(encoding='utf-8')
 assert len(re.findall(r'^### Slide \d+',outline,re.M))==12
 for i in range(1,6):assert f'## Section 0{i}:' in outline
 assert outline.index('## Web Development checklist')>outline.index('## Section 05:')
 assets=json.loads((ROOT/'submission/presentation/assets.json').read_text())['assets']
 assert len(assets)==63
 for row in assets:
  p=ROOT/row['path'];assert p.stat().st_size==row['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256']
 for p in (ROOT/'submission/diagrams').glob('*.svg'):ET.parse(p)
 for revision,paths in [('57364f1',['backend/app','frontend/src']),('1437068',['benchmarks'])]:
  assert subprocess.run(['git','diff','--quiet',revision,'--',*paths],cwd=ROOT).returncode==0
 e=json.loads((ROOT/'submission/release-verification.json').read_text())
 assert e['regression']['total_passed']==231 and len(e['accounts'])==7
 assert len({a['role'] for a in e['accounts']})==4
 assert all(a['login_http']==200 for a in e['accounts'])
 assert e['owner_preservation']['business_hash']=='129eaeab0a65a416d9cd6b621d1ddd441ad6c57c9e44cc3b04bf092abbefbcd4'
 secrets=[Settings().session_secret.get_secret_value().encode()]
 local=ROOT/'.tmp/task06-demo/local.json'
 if local.exists():secrets.append(json.loads(local.read_text())['session_secret'].encode())
 names=subprocess.check_output(['git','ls-files','--cached','--others','--exclude-standard'],cwd=ROOT,text=True).splitlines()
 for name in names:
  p=ROOT/name
  if p.is_file() and p.suffix.lower() not in ('.png','.jpg','.jpeg'):
   assert all(secret not in p.read_bytes() for secret in secrets),'Configured secret found in '+name
 if not args.allow_unpackaged:
  artifacts=json.loads((ROOT/'submission/release-artifacts.json').read_text())
  for row in artifacts['archives']:
   p=ROOT/row['path'];assert p.stat().st_size==row['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256']
 print('Validated release links, 19 report sections, 12 ordered slides, 63 genuine asset references, XML diagrams, 231 tests/four roles, unchanged application/benchmarks and secret exclusion'+('; archive hashes pending initial packaging.' if args.allow_unpackaged else '; local archive hashes verified.'))
if __name__=='__main__':main()
