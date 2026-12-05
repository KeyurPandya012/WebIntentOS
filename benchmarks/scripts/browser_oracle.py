"""Read-only independent oracle for browser trials, bound to benchmark fixtures."""
from common import *
import argparse
parser=argparse.ArgumentParser();parser.add_argument('--scenario',required=True);parser.add_argument('--input',required=True);args=parser.parse_args()
control=load(TMP/'active-browser.json');path=Path(control['path']).resolve()
assert control['environment']=='test' and path.is_relative_to(TMP.resolve()) and path.name=='case.db'
payload=load(args.input);w=payload.get('workflow');scenario=args.scenario
result=oracle(path,scenario,w) if w else None
with sqlite3.connect(path) as db:
 if not w and scenario=='S03':
  expected={r[0] for r in db.execute('select p.sku from inventory i join products p on p.id=i.product_id where i.on_hand-i.reserved<i.reorder_point')};result=set(payload['visible_codes'])==expected
 if not w and scenario in ('S05','S07'):
  suffix=" and t.assignee_id=? and t.status!='resolved'" if scenario=='S05' else ''
  expected={r[0] for r in db.execute("select t.code from support_tickets t join customers c on c.id=t.customer_id where c.code='CUS-007'"+suffix,(sid('user:support.a'),) if scenario=='S05' else ())};result=set(payload['visible_codes'])==expected
 orders_wrong=db.execute('select count(*) from sales_orders o where o.total_minor!=(select sum(quantity*unit_price_minor) from order_items where order_id=o.id)').fetchone()[0]
 actual=snapshot(path)
 # Independent whole-domain preservation except the exact requested rows.
 template=initialize();before=business_rows(template);after=business_rows(path)
 unchanged=unrelated_unchanged(before,after,scenario)
print(json.dumps({'oracle':bool(result),'unrelated_unchanged':unchanged,'order_total_mismatches':orders_wrong,'state':actual}))
