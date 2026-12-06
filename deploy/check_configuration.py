"""Static deployment checks; does not pretend to build or run a Docker image."""
import hashlib,json,re
from datetime import datetime,timezone
from pathlib import Path
import yaml  # Existing global tooling environment, not an application dependency.
ROOT=Path(__file__).resolve().parents[1]
def main():
 service=yaml.safe_load((ROOT/'render.yaml').read_text())['services'][0]
 assert service['runtime']=='docker' and service['plan']=='free' and service['branch']=='main'
 assert service['autoDeployTrigger']=='commit' and service['healthCheckPath']=='/ready'
 assert 'disk' not in service
 persistent=yaml.safe_load((ROOT/'deploy/render.persistent.yaml').read_text())['services'][0]
 assert persistent['plan']=='0.5c-512mb' and persistent['disk']['mountPath']=='/var/data'
 variables={r['key']:r for r in service['envVars']}
 for key in ['COOKIE_SECURE','SERVE_FRONTEND','SIMULATED_PAYMENTS_ONLY','PUBLIC_DEMO_DEPLOYMENT']:assert variables[key]['value']=='true'
 assert variables['DATABASE_URL']['value']=='sqlite:////tmp/webintentos-demo/webintentos.db'
 assert variables['DEPLOYMENT_PROFILE']['value']=='free-demo'
 assert variables['SESSION_SECRET']['generateValue'] is True
 for key in ['JUDGE_ANALYST_PASSWORD','JUDGE_OPERATIONS_PASSWORD','JUDGE_SUPPORT_PASSWORD']:assert variables[key]['generateValue'] is True
 docker=(ROOT/'Dockerfile').read_text();ignore=(ROOT/'.dockerignore').read_text()
 assert 'COPY . ' not in docker and 'COPY .\n' not in docker
 assert 'node:24-bookworm-slim' in docker and 'python:3.13-slim-bookworm' in docker
 assert 'COPY --from=frontend-build /build/frontend/dist' in docker
 assert 'backend/tests' not in docker and 'benchmarks/' not in docker and 'node_modules' not in docker
 assert '\n**\n' in ignore and '!deploy/bootstrap.py' in ignore and '**/.env' in ignore
 bundles=list((ROOT/'frontend/dist/assets').glob('*.js'));assert bundles
 for p in bundles:
  data=p.read_text();assert 'http://localhost:' not in data and '127.0.0.1:' not in data
  assert '/api/v1' in data
 result={'timestamp_utc':datetime.now(timezone.utc).isoformat(),'yaml_parser':'PyYAML '+yaml.__version__+' in existing global tooling environment','yaml_syntax':'passed','render_fields':'passed local structural checks; not submitted to provider API','same_origin_bundle':'passed: /api/v1, no localhost/127.0.0.1 backend literals','docker_copy_policy':'explicit source allowlist; no test servers or owner data copied','docker_linux_engine':'unavailable','docker_image_build':'NOT RUN','live_tls':'NOT VERIFIED','bundle_files':[{'name':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in bundles]}
 dest=ROOT/'deploy/evidence/task07b';dest.mkdir(exist_ok=True)
 (dest/'configuration-checks.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
 print('YAML, fixed production fields, Docker COPY allowlist and same-origin bundle checks passed; image build and provider validation remain unverified.')
if __name__=='__main__':main()
