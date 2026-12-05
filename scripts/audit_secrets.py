from pathlib import Path
import re
import subprocess
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from app.core.config import Settings
root=Path(__file__).resolve().parents[1]
paths=subprocess.check_output(['git','ls-files','--cached','--others','--exclude-standard'],text=True,cwd=root).splitlines()
patterns=[re.compile(rb'sk-proj-[A-Za-z0-9_-]{20,}'),re.compile(rb'ghp_[A-Za-z0-9]{30,}'),re.compile(rb'-----BEGIN (?:RSA |OPENSSH )?PRIVATE KEY-----')]
secret=Settings().session_secret.get_secret_value().encode()
violations=[]
for name in paths:
    path=root/name
    if not path.is_file() or path.suffix.lower() in {'.png','.jpg','.jpeg'}:continue
    content=path.read_bytes()
    if secret in content or any(p.search(content) for p in patterns):violations.append(name)
bundles=list((root/'frontend/dist').rglob('*'))
for path in bundles:
    if path.is_file() and secret in path.read_bytes():violations.append('frontend/dist/'+path.name)
assert not violations,'Potential sensitive content: '+', '.join(violations)
print('Tracked/new text files and production bundle: secret-pattern and actual server-secret checks passed; values never printed.')
