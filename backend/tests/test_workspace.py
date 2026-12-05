import pytest
from sqlalchemy import select,func
from app.db.models import Payment,Refund,SupportTicket,WorkflowExecution,IntentRequest
from app.db.seed import sid
from conftest import login
from test_engine import post,submit,run


@pytest.mark.parametrize('account',['admin','ops.a','support.a','analyst.a'])
def test_detail_scopes_and_masking(client,account):
    user=login(client,account)
    order=client.get('/api/v1/orders/'+sid('order:101'));assert order.status_code==200
    data=order.json();assert len(data['items'])==2 and data['payments']
    payment=client.get('/api/v1/payments/'+sid('payment:102'));assert payment.status_code==200
    if account=='analyst.a':
        assert data['customer']=={'name':'Customer •••','code':'Masked'}
        assert payment.json()['remaining_minor'] is None and payment.json()['refunds']==[]
        assert client.get('/api/v1/customers/'+sid('customer:7')).status_code==403
        assert client.get('/api/v1/tickets/'+sid('ticket:1')).status_code==403
    elif account=='support.a':
        assert 'email' not in data['customer']
        assert client.get('/api/v1/tickets/'+sid('ticket:2')).status_code==404
        customer=client.get('/api/v1/customers/'+sid('customer:7')).json();assert 'email' not in customer
        assert client.get('/api/v1/eligible-agents').status_code==403
        assert payment.json()['can_refund'] is False
    else:
        assert payment.json()['remaining_minor']==500000 and payment.json()['can_refund']
        assert len(client.get('/api/v1/eligible-agents').json()['items'])==2
    assert client.get('/api/v1/products/'+sid('product:4')).json()['inventory']['available']==2


def test_manual_read_parity_and_context_selection(client):
    user=login(client,'ops.a')
    original=run(client,user,submit(client,user,'Compare SKU-001, SKU-002 and SKU-003'))
    response=post(client,user,'manual-workflows',{'goal':'compare_products','parameters':{'product_codes':['SKU-001','SKU-002','SKU-003']},'context':{'route':'products'}})
    assert response.status_code==200;manual=run(client,user,response.json())
    assert manual['interaction_mode']=='manual'
    a=next(a for a in original['artifacts'] if a['kind']=='products.compare');b=next(a for a in manual['artifacts'] if a['kind']=='products.compare');assert a['data']==b['data']
    context={'route':'products','selected_ids':[r['id'] for r in b['data']['rows']],'cache_artifact_id':b['id']}
    selected=submit(client,user,'Compare selected products',context);assert selected['plan']['cost']==2
    assert selected['plan']['steps']==['products.compare','ui.present']


def test_manual_assign_and_refund_share_gateway(client,app):
    user=login(client,'ops.a')
    w=post(client,user,'manual-workflows',{'goal':'assign_ticket','parameters':{'ticket_code':'TKT-002','staff_name':'support.b@webintent.example','expected_version':1}}).json();w=run(client,user,w)
    assert w['business_status']=='verified'
    with app.state.sessions() as db:assert db.get(SupportTicket,sid('ticket:2')).assignee_id==sid('user:support.b')
    stale=post(client,user,'manual-workflows',{'goal':'assign_ticket','parameters':{'ticket_code':'TKT-002','staff_name':'support.a@webintent.example','expected_version':1}}).json();assert stale['status']=='failed'
    w=post(client,user,'manual-workflows',{'goal':'simulate_refund','parameters':{'payment_code':'PAY-0102','amount_minor':50000,'reason':'Synthetic return','expected_version':1}}).json();w=run(client,user,w)
    assert w['status']=='awaiting_confirmation'
    with app.state.sessions() as db:assert db.scalar(select(func.count()).select_from(Refund))==3
    w=post(client,user,'approvals/'+w['approvals'][0]['id']+'/decision',{'decision':'approve'}).json();w=run(client,user,w)
    artifact=next(a for a in w['artifacts'] if a['kind']=='payments.refund_simulate');assert artifact['data']['remaining_minor']==450000
    run(client,user,w)
    with app.state.sessions() as db:assert db.scalar(select(func.count()).select_from(Refund))==4


def test_manual_report_parity_history_and_inspector(client):
    user=login(client,'analyst.a')
    intent=run(client,user,submit(client,user,'Export November 2026 report'))
    manual=post(client,user,'manual-workflows',{'goal':'export_report','parameters':{'start':'2026-11-01','end':'2026-12-01'}}).json();manual=run(client,user,manual)
    a=next(a for a in intent['artifacts'] if a['kind']=='reports.export');b=next(a for a in manual['artifacts'] if a['kind']=='reports.export');assert a['data']==b['data']
    assert client.get('/api/v1/reports/'+a['id']+'/download').text==client.get('/api/v1/reports/'+b['id']+'/download').text
    assert client.get('/api/v1/report-artifacts').json()['items']
    history=client.get('/api/v1/workflows?status=running').json();assert history['total']==2 and all(r['actor']==user['name'] for r in history['items'])
    assert {r['mode'] for r in history['items']}=={'manual','intent'}
    step=next(s for s in manual['steps'] if s['action_id']=='reports.export');assert step['permissions']==['reports.read','reports.export'] and step['args']['parameters']['start']==b['data']['start']
    assert manual['plan']['goal_predicates']==['report_exported','presented']


@pytest.mark.parametrize('route',['orders','payments'])
def test_extended_filters(client,route):
    login(client)
    assert client.get('/api/v1/'+route+'?start=foo&end=bar').status_code==422
    assert client.get('/api/v1/'+route+'?start=2026-11-01').status_code==422
    result=client.get('/api/v1/'+route+'?start=2026-11-01&end=2026-12-01');assert result.status_code==200 and result.json()['total']>0
    assert client.get('/api/v1/products?category=Computing').json()['total']==12
    assert all(r['priority']=='urgent' for r in client.get('/api/v1/tickets?priority=urgent').json()['items'])


def test_manual_adapter_denies_scope_and_untrusted_facts(client):
    user=login(client,'analyst.a')
    denied=post(client,user,'manual-workflows',{'goal':'simulate_refund','parameters':{'payment_code':'PAY-0102','amount_minor':50000,'reason':'return'}}).json();assert denied['status']=='denied'
    assert post(client,user,'manual-workflows',{'goal':'compare_products','parameters':{'product_ids':[sid('product:1'),sid('product:2')]}}).status_code==422
    assert post(client,user,'manual-workflows',{'goal':'export_report','parameters':{'start':'2020-01-01','end':'2026-12-01'}}).status_code==422
    assert client.get('/api/v1/dashboard/analytics').json()['net_receipts_minor'] is not None
    support=login(client,'support.a');assert client.get('/api/v1/dashboard/analytics').json()['net_receipts_minor'] is None


@pytest.mark.parametrize('goal,parameters,command',[
 ('assign_ticket',{'ticket_code':'TKT-002','staff_name':'support.b@webintent.example'},'Assign TKT-002 to support agent B'),
 ('simulate_refund',{'payment_code':'PAY-0102','amount_minor':50025,'reason':'synthetic return'},'Simulate a refund of INR 500.25 for PAY-0102 because of synthetic return')])
def test_manual_intent_write_equivalence_from_identical_state(template_database,tmp_path,goal,parameters,command):
    import shutil
    from fastapi.testclient import TestClient
    from app.core.config import Settings
    from app.main import create_app
    outcomes=[]
    for mode in ('manual','intent'):
        target=tmp_path/(mode+'.db');shutil.copyfile(template_database,target)
        app=create_app(Settings(app_env='test',database_url='sqlite:///'+target.as_posix(),session_secret='paired-isolated-fixture-secret-32-characters'))
        with TestClient(app) as c:
            user=login(c,'ops.a')
            w=post(c,user,'manual-workflows',{'goal':goal,'parameters':parameters}).json() if mode=='manual' else submit(c,user,command)
            w=run(c,user,w)
            if goal=='simulate_refund':
                assert w['status']=='awaiting_confirmation';w=post(c,user,'approvals/'+w['approvals'][0]['id']+'/decision',{'decision':'approve'}).json();w=run(c,user,w)
            assert w['business_status']=='verified'
            with app.state.sessions() as db:
                if goal=='assign_ticket':
                    row=db.get(SupportTicket,sid('ticket:2'));outcomes.append((row.assignee_id,row.version))
                else:
                    rows=list(db.scalars(select(Refund).where(Refund.payment_id==sid('payment:102'))));payment=db.get(Payment,sid('payment:102'))
                    outcomes.append(([(r.amount_minor,r.currency,r.status) for r in rows],payment.amount_minor-sum(r.amount_minor for r in rows),payment.status,payment.version))
        app.state.engine.dispose()
    assert outcomes[0]==outcomes[1]


def test_selected_record_context_is_scoped_and_server_resolved(client):
    user=login(client,'ops.a')
    w=submit(client,user,'Find why the selected payment failed',{'route':'payments','selected_entity_type':'payments','selected_entity_code':'PAY-0101'})
    assert w['intent']['parameters']['payment_id']==sid('payment:101') and w['status']=='planned'
    support=login(client,'support.a')
    blocked=submit(client,support,'Find why the selected payment failed',{'route':'payments','selected_entity_type':'payments','selected_entity_code':'PAY-0002'})
    assert blocked['status']=='failed'
    assert post(client,support,'intents',{'text':'Show low stock','context':{'selected_entity_type':'payments','selected_entity_code':'DROP TABLE'}}).status_code==422
