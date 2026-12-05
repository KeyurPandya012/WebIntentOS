from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient

from app.core.config import ROOT, Settings
from app.db.seed import seed_database
from app.main import create_app

TEST_PASSWORD = 'Fixture-only-password-2026!'
ORIGIN = 'http://localhost:5173'


def migrate(url):
    config = Config(str(ROOT / 'backend/alembic.ini'))
    config.attributes['database_url'] = url
    command.upgrade(config, 'head')


@pytest.fixture(scope='session')
def template_database(tmp_path_factory):
    path = tmp_path_factory.mktemp('template') / 'seed.db'
    settings = Settings(app_env='test', database_url=f'sqlite:///{path.as_posix()}', session_secret='isolated-test-secret-value-32-characters')
    migrate(settings.database_url)
    app = create_app(settings)
    with app.state.sessions.begin() as db:
        seed_database(db, TEST_PASSWORD)
    app.state.engine.dispose()
    return path


@pytest.fixture
def app(template_database, tmp_path):
    import shutil
    target = tmp_path / 'test.db'
    shutil.copyfile(template_database, target)
    settings = Settings(app_env='test', database_url=f'sqlite:///{target.as_posix()}', session_secret='isolated-test-secret-value-32-characters')
    app = create_app(settings)
    yield app
    app.state.engine.dispose()


@pytest.fixture
def client(app):
    with TestClient(app) as client:
        yield client


def login(client, username='admin'):
    response = client.post('/api/v1/auth/login', headers={'Origin': ORIGIN}, json={'email': username + '@webintent.example', 'password': TEST_PASSWORD})
    assert response.status_code == 200, response.text
    return response.json()
