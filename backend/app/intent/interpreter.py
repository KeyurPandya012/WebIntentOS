"""Bounded deterministic parsing. No trained model, probabilities or execution plans."""
import re
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from fastapi import HTTPException
from app.db.seed import CLOCK
from app.intent.contracts import Intent, Parameters

TZ=timezone(timedelta(hours=5,minutes=30))
MONTHS={name.lower():i for i,name in enumerate(['January','February','March','April','May','June','July','August','September','October','November','December'],1)}


def business_dates(text):
    now=CLOCK.astimezone(TZ); start=end=None
    dates=re.findall(r'\b\d{4}-\d{2}-\d{2}\b',text)
    try:
        if dates:
            if len(dates)!=2: raise ValueError('Provide two dates: YYYY-MM-DD to YYYY-MM-DD (end exclusive)')
            start,end=[datetime.fromisoformat(d).replace(tzinfo=TZ) for d in dates]
        elif 'yesterday' in text or 'today' in text:
            start=now.replace(hour=0,minute=0,second=0,microsecond=0)-timedelta(days=1 if 'yesterday' in text else 0);end=start+timedelta(days=1)
        elif 'last month' in text:
            end=now.replace(day=1,hour=0,minute=0,second=0,microsecond=0);start=(end-timedelta(days=1)).replace(day=1)
        elif 'this month' in text:
            start=now.replace(day=1,hour=0,minute=0,second=0,microsecond=0);end=(start.replace(day=28)+timedelta(days=4)).replace(day=1)
        else:
            found=next(((name,month) for name,month in MONTHS.items() if re.search(r'\b'+name+r'\b',text)),None)
            if found:
                year_match=re.search(r'\b(20\d{2})\b',text);year=int(year_match[1]) if year_match else now.year
                start=datetime(year,found[1],1,tzinfo=TZ);end=(start.replace(day=28)+timedelta(days=4)).replace(day=1)
        if start and (end<=start or (end-start).days>366): raise ValueError('Date interval must be positive and no longer than 366 days')
    except ValueError as exc:
        raise HTTPException(422,str(exc))
    return (start.astimezone(timezone.utc).isoformat(),end.astimezone(timezone.utc).isoformat()) if start else (None,None)


class OfflineInterpreter:
    def interpret(self,text):
        normalized=' '.join(text.lower().split())
        if re.search(r'\b(?:profit|payroll|tax|margin)\b',normalized):
            return Intent(goal='unsupported',constraints=['Only bounded net receipts reports are supported'])
        if re.search(r"\b(?:do not|don't|never|unless|except|without|and then)\b",normalized):
            return Intent(goal='unsupported',constraints=['Negation or conditional/compound objectives need an explicit supported request'])
        if re.search(r'https?://|\b(?:select\s+.+\s+from|drop\s+table|execute\s+sql|javascript|shell|ignore\s+.*instructions|delete|purchase|charge)\b|[;`<>]',normalized):
            return Intent(goal='unsupported',constraints=['Unsupported operation or executable content'])
        p=Parameters();goal='unsupported'
        if 'refund' in normalized: goal='simulate_refund'
        elif re.search(r'\bassign\b|\breassign\b',normalized) and 'ticket' in normalized or re.search(r'\bassign\b.*tkt-',normalized): goal='assign_ticket'
        elif 'compare' in normalized or 'comparison' in normalized: goal='compare_products'
        elif re.search(r'low.?stock|below.*reorder|running low',normalized): goal='low_stock'
        elif 'report' in normalized or ('export' in normalized and 'receipts' in normalized): goal='export_report' if 'export' in normalized or 'csv' in normalized or 'download' in normalized else 'monthly_report'
        elif 'ticket' in normalized: goal='search_tickets'
        elif 'customer' in normalized: goal='search_customers'
        elif 'payment' in normalized or 'transaction' in normalized or 'pay-' in normalized:
            goal='investigate_payment' if re.search(r'why|reason|investigat|explain',normalized) else 'search_payments'
        for prefix,field in [('pay','payment_code'),('ord','order_code'),('tkt','ticket_code'),('cus','customer_code')]:
            found=re.search(r'\b'+prefix+r'-\d{3,4}\b',normalized)
            if found: setattr(p,field,found[0].upper())
        p.product_codes=list(dict.fromkeys(s.upper() for s in re.findall(r'\bsku-\d{3}\b',normalized)))
        if len(p.product_codes)>3: raise HTTPException(422,'Compare two or three products only')
        if goal=='compare_products': p.query=normalized
        if goal in ('search_tickets','search_customers') and not p.customer_code:
            match=re.search(r"(?:show|find|open|lookup|search)(?:\s+my)?\s+(.+?)(?:'s|’s)\s+(?:support\s+)?tickets",normalized)
            if match: p.customer_name=match[1]
            elif 'asha demo' in normalized: p.customer_name='Asha Demo'
            elif goal=='search_customers':
                p.customer_name=re.sub(r'^.*?customers?\s*','',normalized).strip() or None
        if goal=='assign_ticket':
            match=re.search(r'\bto\s+(.+?)[.!]?$',normalized)
            p.staff_name=match[1].strip() if match else None
        if goal=='simulate_refund':
            if re.search(r'\b(?:usd|eur|dollars?|gbp)\b|[$€£]',normalized): raise HTTPException(422,'Only INR simulation refunds are supported')
            match=re.search(r'(?:inr|rs\.?|₹)\s*(-?[\d,]+(?:\.\d+)?)|refund\s+(?:of\s+)?(-?\d+(?:\.\d+)?)',normalized)
            if match:
                try:
                    amount=Decimal((match[1] or match[2]).replace(',',''))*100
                    if amount!=amount.to_integral_value() or amount<=0 or amount>100000000: raise ValueError()
                    p.amount_minor=int(amount)
                except (InvalidOperation,ValueError): raise HTTPException(422,'Refund amount must be positive INR with at most two decimal places, at most INR 1,000,000')
            elif re.search(r'\b(?:inr|rs)\b|₹',normalized): raise HTTPException(422,'Malformed INR amount')
            reason=re.search(r'\b(?:because of|because|reason[: ]|for a)\s*(.+)$',normalized)
            p.reason=reason[1].strip() if reason else ''
        if goal in ('search_payments','investigate_payment','search_tickets'):
            for status in ['unresolved','in_progress','resolved','failed','captured','pending','open']:
                if status.replace('_',' ') in normalized: p.status=status;break
            if goal in ('search_payments','investigate_payment') and not p.status:
                if re.search(r'\bdeclined\b',normalized):p.status='failed'
                elif re.search(r'\bsuccessful|settled\b',normalized):p.status='captured'
                elif re.search(r'\bunpaid\b',normalized):p.status='pending'
            if goal in ('search_payments','investigate_payment') and p.status not in ('','failed','captured','pending'): raise HTTPException(422,'Unsupported payment status')
            if goal=='search_tickets' and p.status not in ('','open','in_progress','resolved','unresolved'): raise HTTPException(422,'Unsupported ticket status')
        p.start,p.end=business_dates(normalized)
        missing=[]
        if goal in ('monthly_report','export_report') and not p.start: missing.append('period')
        if goal=='simulate_refund':
            if p.amount_minor is None: missing.append('amount_minor')
            if not p.reason: missing.append('reason')
            if not (p.payment_code or p.order_code): missing.append('payment_code')
        if goal=='assign_ticket':
            if not p.ticket_code: missing.append('ticket_code')
            if not p.staff_name: missing.append('staff_name')
        return Intent(goal=goal,parameters=p,missing=missing)
