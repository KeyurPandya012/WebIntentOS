"""Reference genuine large assets; export installed license metadata and diagrams."""
import hashlib,html,importlib.metadata as md,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];S=ROOT/'submission'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def text(path,body):path.parent.mkdir(parents=True,exist_ok=True);path.write_text(body.rstrip()+'\n',encoding='utf-8')
def diagram(name,title,labels,edges):
 # Repository-native vector drawings, not product screenshots or measured graphs.
 width=1200;height=160+len(labels)*82
 parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{html.escape(title)}">',
 '<defs><marker id="arrow" markerWidth="10" markerHeight="10" refX="8" refY="3" orient="auto"><path d="M0,0 L0,6 L9,3 z" fill="#356ee5"/></marker></defs>',f'<rect width="100%" height="100%" fill="#f6f8fc"/><text x="60" y="55" font-family="Arial,sans-serif" font-size="28" font-weight="bold" fill="#172b49">{html.escape(title)}</text>']
 for i,label in enumerate(labels):
  y=95+i*82
  parts.append(f'<rect x="130" y="{y}" width="940" height="56" rx="10" fill="white" stroke="#cbd5e1"/><text x="155" y="{y+35}" font-family="Arial,sans-serif" font-size="21" fill="#172b49">{html.escape(label)}</text>')
  if i<len(labels)-1:parts.append(f'<path d="M600,{y+57} L600,{y+78}" stroke="#356ee5" stroke-width="2" marker-end="url(#arrow)"/>')
 parts.append('</svg>');text(S/'diagrams'/(name+'.svg'),'\n'.join(parts))
 text(S/'diagrams'/(name+'.mmd'),'flowchart TD\n'+'\n'.join(f'  N{i}["{label}"]' for i,label in enumerate(labels))+'\n'+'\n'.join(f'  N{a} --> N{b}' for a,b in edges))
def main():
 S.mkdir(exist_ok=True)
 diagram('architecture','Implemented application boundaries',[
 'React / TypeScript workspace: manual controls and written objectives',
 'FastAPI: authenticated session, Origin / CSRF, trusted role and resource scope',
 'Offline grammar and scoped entity resolver; current state and validated cache',
 'Bounded state-space Dijkstra: grounded actions, policy and preconditions',
 'Shared registered-action gateway: manual and intent execution',
 'SQLite transaction: business state, workflow, approval, artifact and audit',
 'Fresh-state verification; browser renders result and separately acknowledges'],[(i,i+1) for i in range(6)])
 diagram('workflow','One supported objective, separate business and presentation evidence',[
 '1. User submits an objective from an authenticated workspace',
 '2. Parse typed goal, resolve scoped entities or request clarification',
 '3. Build current state and review a bounded least-cost plan',
 '4. User executes; sensitive refund simulation pauses for exact approval',
 '5. Recheck authority / versions; execute registered action transactionally',
 '6. Verify fresh persisted state; reconcile durable evidence on safe resume',
 '7. Apply allowlisted UI effects; acknowledge the matching rendered result'],[(i,i+1) for i in range(6)])
 files=[]
 for folder in ['benchmarks/charts','benchmarks/screenshots']:
  for p in sorted((ROOT/folder).iterdir()):
   if p.suffix in ('.png','.svg','.json'):files.append({'path':p.relative_to(ROOT).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)})
 text(S/'presentation/assets.json',json.dumps({'policy':'References original measured figures and genuine captures; no large files copied','application_source':'57364f1','assets':files},indent=2))
 lines=['# Submission asset index','', 'Paths below are repository-relative. PNG/SVG pairs share a `.source.json` describing their measured source. Hashes and bytes: [presentation/assets.json](presentation/assets.json). Large assets remain in their original directories.','', '| Asset | Exact path |','| --- | --- |']
 for row in files:lines.append('| '+Path(row['path']).name+' | ['+row['path']+'](../'+row['path']+') |')
 lines+=['','Editable diagrams: [architecture.svg](diagrams/architecture.svg), [architecture.mmd](diagrams/architecture.mmd), [workflow.svg](diagrams/workflow.svg), [workflow.mmd](diagrams/workflow.mmd). Diagrams illustrate implementation; they are not product screenshots or benchmark graphs.','', 'Narrative content: [presentation](../docs/PRESENTATION_CONTENT.md), [video script](../docs/DEMO_VIDEO_SCRIPT.md), [runbook](../docs/DEMO_RUNBOOK.md), [quick commands](../docs/QUICK_DEMO_COMMANDS.md), [form copy](../docs/HACKATHON_SUBMISSION.md), [evaluation](../docs/FINAL_EVALUATION_SUMMARY.md), [AI disclosure](../docs/AI_USE_DISCLOSURE.md), [limitations](../docs/KNOWN_LIMITATIONS.md), [dependencies](../docs/DEPENDENCIES.md), [license notices](../docs/THIRD_PARTY_NOTICES.md).','', 'Screenshot roles/source revisions and test-fault provenance: [genuine screenshot index](../benchmarks/SCREENSHOT_INDEX.md). QA refund-confirmation image is INR 100.25; formal refund scenario/result is INR 500.']
 text(S/'ASSET_INDEX.md','\n'.join(lines))
 packages=[];notices=[]
 def add_notice(label,path):
  try:content=path.read_text(encoding='utf-8',errors='replace')
  except OSError:return
  notices.extend(['='*72,label+' / '+path.name,'='*72,content,''])
 for line in (ROOT/'backend/requirements.lock.txt').read_text().splitlines():
  if '==' not in line:continue
  name,version=line.split('==',1);dist=md.distribution(name);meta=dist.metadata
  packages.append({'ecosystem':'python','name':name,'locked_version':version,'installed_version':dist.version,'license':meta.get('License-Expression') or meta.get('License') or 'not declared in metadata'})
  for f in dist.files or []:
   if re.match(r'(?i)^(license|licence|copying|notice)',Path(str(f)).name):add_notice(name+' '+dist.version,Path(dist.locate_file(f)))
 lock=json.loads((ROOT/'frontend/package-lock.json').read_text())
 for key,data in lock['packages'].items():
  if not key:continue
  folder=ROOT/'frontend'/key;meta_file=folder/'package.json'
  if meta_file.exists():
   meta=json.loads(meta_file.read_text(encoding='utf-8'))
   packages.append({'ecosystem':'npm','name':meta['name'],'locked_version':data['version'],'installed_version':meta['version'],'license':meta.get('license','not declared in metadata'),'development':data.get('dev',False)})
   for p in folder.iterdir():
    if p.is_file() and re.match(r'(?i)^(license|licence|copying|notice)',p.name):add_notice(meta['name']+' '+meta['version'],p)
  else:packages.append({'ecosystem':'npm','name':key,'locked_version':data.get('version'),'installed_version':None,'license':data.get('license','not declared'),'note':'platform-specific lock entry not installed locally'})
 text(S/'dependencies.json',json.dumps({'source':'Actual locked and installed package metadata; license metadata is not a legal review','packages':packages},indent=2))
 text(S/'THIRD_PARTY_NOTICES.txt','\n'.join(notices))
 print(f'Referenced {len(files)} real assets; exported {len(packages)} lock entries and installed upstream license notices; two editable diagram pairs.')
if __name__=='__main__':main()
