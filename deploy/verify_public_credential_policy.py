"""Validate the single authorized public credential exception without printing it."""
import json,re
from pathlib import Path
from audit_repository import mask_authorized_public_cell,has_configured_secret
ROOT=Path(__file__).resolve().parents[1]

def main():
 data=(ROOT/'README.md').read_bytes()
 match=re.search(rb'(?m)^\| Analyst \(recommended\).*$',data);assert match
 row=match.group(0);password=re.search(rb'`analyst\.a@webintent\.example` \| `([^`]+)`',row).group(1)
 assert password not in mask_authorized_public_cell('README.md',row)
 assert mask_authorized_public_cell('docs/other.md',row)==row
 assert mask_authorized_public_cell('README.md',password)==password
 wrong_role=row.replace(b'Analyst (recommended)',b'Operations Manager')
 assert mask_authorized_public_cell('README.md',wrong_role)==wrong_role
 wrong_email=row.replace(b'analyst.a@',b'ops.a@')
 assert mask_authorized_public_cell('README.md',wrong_email)==wrong_email
 wrong_password=row.replace(password,b'A'*32)
 assert mask_authorized_public_cell('README.md',wrong_password)==wrong_password
 assert password in mask_authorized_public_cell('README.md',row+b'\nOutside cell: '+password)
 token=bytes([103,104,112,95])+b'A'*36
 assert token in mask_authorized_public_cell('README.md',row+b'\n'+token)
 assert password not in mask_authorized_public_cell('README.md',row.replace(b'\r',b'')+b'\r\n')
 assert password in mask_authorized_public_cell('README.md',row+b'\n'+row)
 assert not has_configured_secret('README.md',row,[],[password])
 assert has_configured_secret('README.md',row,[password],[password])
 print('12 credential-exception checks passed: one exact cell only; private values, other files, roles, accounts, values, duplicates, outside-cell copies and token checks retain protection.')

if __name__=='__main__':main()
