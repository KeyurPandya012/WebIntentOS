from datetime import timedelta

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy import func, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm.exc import StaleDataError

from app.auth.security import password_hasher
from app.core.config import Settings
from app.db.models import Customer, DemoMetadata, Inventory, OrderItem, Payment, Product, Refund, SalesOrder, Session, SupportTicket, User, utcnow
from app.db.seed import business_hash, seed_database, sid, validate_database
from app.main import create_app
from conftest import ORIGIN, TEST_PASSWORD, login, migrate


def test_health_readiness_and_error_contract(client):
    assert client.get('/health').json() == {'status': 'ok'}
    assert client.get('/ready').status_code == 200
    r = client.get('/api/v1/orders')
    assert r.status_code == 401 and r.json()['correlation_id'] == r.headers['x-request-id']


def test_unmigrated_database_not_ready(tmp_path):
    settings = Settings(app_env='test', database_url=f'sqlite:///{(tmp_path / "empty.db").as_posix()}', session_secret='isolated-test-secret-value-32-characters')
    with TestClient(create_app(settings)) as c:
        assert c.get('/health').status_code == 200
        assert c.get('/ready').status_code == 503


def test_dataset_integrity_and_canonical_prerequisites(app):
    with app.state.sessions() as db:
        result = validate_database(db)
        assert result['counts'] == {'roles':4,'users':7,'customers':120,'products':60,'inventory':60,'sales_orders':600,'order_items':1200,'payments':700,'refunds':3,'support_tickets':100}
        assert db.get(SupportTicket,sid('ticket:1')).customer_id == sid('customer:7')
        assert db.get(SupportTicket,sid('ticket:2')).status == 'open'
        assert db.get(Customer,sid('customer:8')).name == 'Asha Demo'
        assert db.scalar(select(func.min(SalesOrder.placed_at))).year == 2025
        for user in db.scalars(select(User)):
            assert user.password_hash.startswith('$argon2id$')


def test_seed_reproducibility_and_guarded_reset(app):
    with app.state.sessions.begin() as db:
        before = business_hash(db)
        with pytest.raises(ValueError, match='populated'):
            seed_database(db, TEST_PASSWORD)
    with app.state.sessions.begin() as db:
        result = seed_database(db, TEST_PASSWORD, reset=True)
        assert result['business_hash'] == before
    with app.state.sessions.begin() as db:
        db.get(DemoMetadata,'fixture_version').value = 'foreign-database'
    with app.state.sessions() as db:
        with pytest.raises(ValueError, match='Unrecognized'):
            seed_database(db, TEST_PASSWORD, reset=True)


@pytest.mark.parametrize('kind',['foreign_key','stock','money','status','unique'])
def test_database_constraints(app, kind):
    with app.state.sessions() as db:
        assert db.execute(text('PRAGMA foreign_keys')).scalar() == 1
        if kind == 'foreign_key':
            db.add(OrderItem(order_id='missing', product_id='missing',quantity=1,unit_price_minor=100))
        elif kind == 'stock':
            db.get(Inventory,sid('inventory:4')).reserved = 1000
        elif kind == 'money':
            db.get(Payment,sid('payment:102')).amount_minor = -1
        elif kind == 'status':
            db.get(SupportTicket,sid('ticket:1')).status = 'invented'
        else:
            db.get(Customer,sid('customer:8')).email = db.get(Customer,sid('customer:7')).email
        with pytest.raises(IntegrityError):
            db.commit()


def test_optimistic_version_conflict(app):
    with app.state.sessions() as a, app.state.sessions() as b:
        first=a.get(Customer,sid('customer:1')); second=b.get(Customer,sid('customer:1'))
        first.region='Changed'; a.commit()
        second.region='Stale'
        with pytest.raises(StaleDataError): b.commit()


@pytest.mark.parametrize('account,role',[('admin','administrator'),('ops.a','operations_manager'),('support.a','support_agent'),('analyst.a','analyst')])
def test_authentication_roles_and_cookie(client,account,role):
    user=login(client,account)
    assert user['role']==role and user['csrf_token']
    assert client.get('/api/v1/auth/me').json()['id']==user['id']
    assert 'HttpOnly' in client.cookies.jar._cookies['testserver.local']['/']['webintent_session']._rest


@pytest.mark.parametrize('path',['products','inventory','orders','payments','customers','tickets','dashboard/summary'])
def test_unauthenticated_reads(client,path):
    assert client.get('/api/v1/'+path).status_code==401


def test_wrong_password_strict_input_and_login_origin(client):
    body={'email':'admin@webintent.example','password':'incorrect'}
    assert client.post('/api/v1/auth/login',headers={'Origin':ORIGIN},json=body).status_code==401
    assert client.post('/api/v1/auth/login',json=body).status_code==403
    body['role']='administrator'
    response=client.post('/api/v1/auth/login',headers={'Origin':ORIGIN},json=body)
    assert response.status_code==422 and 'incorrect' not in response.text


def test_logout_csrf_origin_and_revocation(client,app):
    user=login(client); raw=client.cookies.get('webintent_session')
    assert client.post('/api/v1/auth/logout',headers={'Origin':ORIGIN}).status_code==403
    assert client.post('/api/v1/auth/logout',headers={'Origin':'https://evil.example','X-CSRF-Token':user['csrf_token']}).status_code==403
    assert client.post('/api/v1/auth/logout',headers={'Origin':ORIGIN,'X-CSRF-Token':user['csrf_token']}).status_code==204
    client.cookies.set('webintent_session',raw)
    assert client.get('/api/v1/auth/me').status_code==401
    with app.state.sessions() as db: assert db.scalar(select(Session)).revoked_at is not None


def test_session_expiry_uses_real_clock(client,app):
    login(client)
    with app.state.sessions.begin() as db: db.scalar(select(Session)).expires_at=utcnow()-timedelta(seconds=1)
    assert client.get('/api/v1/auth/me').status_code==401


def test_login_throttle(client):
    for _ in range(5):
        assert client.post('/api/v1/auth/login',headers={'Origin':ORIGIN},json={'email':'nobody@webintent.example','password':'bad'}).status_code==401
    assert client.post('/api/v1/auth/login',headers={'Origin':ORIGIN},json={'email':'nobody@webintent.example','password':'bad'}).status_code==429


@pytest.mark.parametrize('account',['admin','ops.a','support.a','analyst.a'])
def test_role_permission_matrix(client,account):
    login(client,account)
    for path in ['products','inventory','orders','payments','dashboard/summary']:
        assert client.get('/api/v1/'+path).status_code==200
    for path in ['customers','tickets']:
        assert client.get('/api/v1/'+path).status_code==(403 if account=='analyst.a' else 200)
    # No mutation gateway exists; even admin cannot execute a refund in Task 01.
    assert client.post('/api/v1/payments/refund').status_code==404


def test_support_scope_and_minimum_context(client,app):
    user=login(client,'support.a')
    with app.state.sessions() as db:
        assigned=list(db.scalars(select(SupportTicket).where(SupportTicket.assignee_id==user['id'])))
        customer_ids={t.customer_id for t in assigned}; order_ids={t.order_id for t in assigned}
        expected_payments=set(db.scalars(select(Payment.id).where(Payment.order_id.in_(order_ids))))
    for path,expected in [('tickets',{t.id for t in assigned}),('customers',customer_ids),('orders',order_ids),('payments',expected_payments)]:
        response=client.get('/api/v1/'+path+'?page_size=100').json()
        assert {r['id'] for r in response['items']}==expected
        assert all('email' not in r for r in response['items'])
    assert client.get('/api/v1/tickets?q=TKT-002').json()['total']==0
    dashboard=client.get('/api/v1/dashboard/summary').json()
    assert dashboard['total_orders'] is None and dashboard['captured_minor'] is None


def test_analyst_masking(client):
    login(client,'analyst.a')
    orders=client.get('/api/v1/orders').json()['items']
    assert all(r['customer']=='Customer •••' and r['customer_code']=='Masked' for r in orders)
    assert 'customer' not in client.get('/api/v1/payments').json()['items'][0]


@pytest.mark.parametrize('query',['page=0','page_size=101','page_size=0','q='+('x'*101),'status=garbage'])
def test_pagination_validation(client,query):
    login(client)
    assert client.get('/api/v1/orders?'+query).status_code==422


def test_pagination_filters_and_dashboard_oracle(client,app):
    login(client)
    first=client.get('/api/v1/orders?page_size=10').json()
    second=client.get('/api/v1/orders?page_size=10&page=2').json()
    assert first['total']==600 and len(first['items'])==10
    assert not {r['id'] for r in first['items']} & {r['id'] for r in second['items']}
    failed=client.get('/api/v1/payments?q=PAY-0101').json()['items'][0]
    assert failed['failure_code']=='insufficient_funds'
    low=client.get('/api/v1/inventory?low_stock=true').json()
    assert any(r['sku']=='SKU-004' and r['available']==2 for r in low['items'])
    summary=client.get('/api/v1/dashboard/summary').json()
    with app.state.sessions() as db:
        payments=list(db.scalars(select(Payment)))
        assert summary['captured_minor']==sum(p.amount_minor for p in payments if p.status=='captured')
        assert summary['failed_payments']==sum(p.status=='failed' for p in payments)
        assert summary['open_tickets']==sum(t.status!='resolved' for t in db.scalars(select(SupportTicket)))
    assert sum(m['amount_minor'] for m in summary['monthly'])==summary['captured_minor']


def test_restart_preserves_business_state(app):
    with app.state.sessions() as db: before=business_hash(db)
    settings=app.state.settings; app.state.engine.dispose()
    restarted=create_app(settings)
    with TestClient(restarted) as client:
        login(client)
        assert client.get('/api/v1/orders').json()['total']==600
    with restarted.state.sessions() as db: assert business_hash(db)==before
    restarted.state.engine.dispose()


@pytest.mark.parametrize('changes',[{'session_secret':''},{'app_env':'production','cookie_secure':False},{'simulated_payments_only':False}])
def test_unsafe_configuration_rejected(changes):
    with pytest.raises(ValidationError): Settings(**changes)


def test_local_password_setup_preserves_data_and_revokes_sessions(app,client,monkeypatch):
    from scripts import set_passwords
    login(client)
    with app.state.sessions() as db: before=business_hash(db)
    monkeypatch.setattr(set_passwords,'Settings',lambda: app.state.settings)
    monkeypatch.setattr(set_passwords.getpass,'getpass',lambda _: 'Replacement-test-fixture-password!')
    set_passwords.main()
    assert client.get('/api/v1/auth/me').status_code==401
    with app.state.sessions() as db:
        assert business_hash(db)==before
        assert all(password_hasher.verify(u.password_hash,'Replacement-test-fixture-password!') for u in db.scalars(select(User)))
    response=client.post('/api/v1/auth/login',headers={'Origin':ORIGIN},json={'email':'admin@webintent.example','password':'Replacement-test-fixture-password!'})
    assert response.status_code==200
