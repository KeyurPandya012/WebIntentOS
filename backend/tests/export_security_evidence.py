"""Export sanitized actual test/scan evidence; run after documented Task 04 checks."""
import json
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[2]
TMP=ROOT/'.tmp'
DEST=ROOT/'docs/evidence'


def read_json(name):
    raw=(TMP/name).read_bytes()
    return json.loads(raw.decode('utf-16' if raw.startswith((b'\xff\xfe',b'\xfe\xff')) else 'utf-8-sig'))

def cases(name):
    root=ET.parse(TMP/name).getroot();output=[]
    for case in root.iter('testcase'):
        properties={p.attrib['name']:json.loads(p.attrib['value']) for p in case.findall('./properties/property') if p.attrib['name'] in ('before','after')}
        output.append({'test':case.attrib['classname']+'::'+case.attrib['name'],'duration_seconds':float(case.attrib.get('time',0)),
                       'outcome':'failed' if case.find('failure') is not None or case.find('error') is not None else 'skipped' if case.find('skipped') is not None else 'passed',**properties})
    return output


if __name__=='__main__':
    DEST.mkdir(exist_ok=True)
    full=cases('task04-verified-results.xml');integrity=cases('task04-integrity-results.xml')
    assert len(full)==199 and all(c['outcome']=='passed' for c in full)
    assert len(integrity)==70 and all(c['outcome']=='passed' for c in integrity)
    (DEST/'task04-integrity.json').write_text(json.dumps({'kind':'actual isolated-fixture JUnit outcomes with independently queried before/after rows','date':'2026-12-05',
        'full_backend_suite':{'passed':len(full),'failed':0,'skipped':0},'targeted_integrity_cases':integrity,
        'planner_oracle_cases':[c for c in full if 'test_planner_oracle' in c['test']], 'owner_database':read_json('task04-owner-final.json')},indent=2)+'\n',encoding='utf-8')
    before=read_json('task04-pip-audit.json');after=read_json('task04-pip-audit-final.json');npm=read_json('task04-npm-audit.json')
    findings=[{'package':p['name'],'version':p['version'],'advisories':[{'id':v['id'],'fix_versions':v['fix_versions']} for v in p['vulns']]} for p in before['dependencies'] if p.get('vulns')]
    assert not any(p.get('vulns') for p in after['dependencies'])
    (DEST/'task04-dependency-audit.json').write_text(json.dumps({'date':'2026-12-05','python_tool':'pip-audit 2.10.1','python_command':'pip-audit -r backend/requirements.lock.txt --no-deps --disable-pip --format json',
        'initial_findings':findings,'final_packages':[{'name':p['name'],'version':p['version']} for p in after['dependencies']],
        'final_known_findings':0,'npm_tool':'npm 11.13.0','npm_command':'npm audit --json','npm_metadata':npm['metadata'],
        'limits':['Public advisory snapshot, not absence-of-vulnerability certification','Python fully pinned lockfile has no package hashes','Only package names and versions sent; audit-tool environment excluded from app lock']},indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'backend_passed':len(full),'integrity_cases':len(integrity),'python_packages':len(after['dependencies']),'known_findings':0}))
