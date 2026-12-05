"""Export final QA observations from actual test logs and JUnit, never guessed totals."""
import json,re,xml.etree.ElementTree as ET
from common import *
def text_file(name):
 b=(ROOT/'.tmp'/name).read_bytes();return b.decode('utf-16' if b.startswith((b'\xff\xfe',b'\xfe\xff')) else 'utf-8-sig')
def main():
 meta=metadata();root=ET.parse(ROOT/'.tmp/task05-final.xml').getroot();cases=list(root.iter('testcase'));failed=sum(c.find('failure') is not None or c.find('error') is not None for c in cases);skipped=sum(c.find('skipped') is not None for c in cases)
 frontend=text_file('task05-final-frontend.txt');browser=text_file('task05-final-browser.txt');build=text_file('task05-final-build.txt');np=json.loads(text_file('task05-npm-audit.json'));py=json.loads(text_file('task05-pip-audit.json'));owner=json.loads(text_file('task05-owner-final.json'))
 f=re.search(r'Tests\s+(\d+) passed',frontend);b=re.search(r'(\d+) passed \(',browser);assert f and b
 rows=[{**meta,'suite':'backend','passed':len(cases)-failed-skipped,'failed':failed,'skipped':skipped,'status':'passed' if failed==0 else 'failed','command':'backend/.venv/Scripts/python.exe -m pytest backend/tests -q --basetemp=.tmp/task05-final --tb=short -o junit_family=xunit1 --junitxml=.tmp/task05-final.xml'},
 {**meta,'suite':'frontend','passed':int(f[1]),'failed':int(re.search(r'(\d+) failed',frontend)[1]) if re.search(r'(\d+) failed',frontend) else 0,'skipped':0,'status':'passed' if 'failed' not in frontend else 'failed','command':'npm test (frontend)'},
 {**meta,'suite':'browser','passed':int(b[1]),'failed':int(re.search(r'(\d+) failed',browser)[1]) if re.search(r'(\d+) failed',browser) else 0,'skipped':0,'status':'passed' if not re.search(r'\d+ failed',browser) else 'failed','command':'npm run smoke (frontend)'},
 {**meta,'suite':'build','passed':None,'failed':None,'skipped':None,'status':'passed' if 'built in' in build else 'failed','command':'npm run build (tsc --noEmit && vite build)'},
 {**meta,'suite':'dependency_audit','status':'completed','python_packages':len(py['dependencies']),'python_known_findings':sum(len(p.get('vulns',[])) for p in py['dependencies']),'npm_metadata':np['metadata'],'command':'pip-audit 2.10.1 and npm audit --json'},
 {**meta,'suite':'owner_preservation','status':owner['integrity'],'counts':owner['counts'],'business_hash':owner['business_hash'],'command':'scripts/seed.ps1 -ValidateOnly'}]
 write('E10_regression',rows);print(json.dumps(rows,indent=2))
if __name__=='__main__':main()
