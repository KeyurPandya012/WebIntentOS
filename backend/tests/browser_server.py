"""Isolated live browser fixture. Never seeds the owner's demonstration database."""
import os
import json
from pathlib import Path
from uuid import uuid4

import uvicorn
from alembic import command
from alembic.config import Config

from app.core.config import ROOT, Settings
from app.db.seed import seed_database
from app.main import create_app

if __name__ == '__main__':
    folder=ROOT / '.tmp'
    folder.mkdir(exist_ok=True)
    url=f'sqlite:///{(folder / ("browser-" + uuid4().hex + ".db")).as_posix()}'
    config=Config(str(ROOT / 'backend/alembic.ini'))
    config.attributes['database_url']=url
    command.upgrade(config,'head')
    settings=Settings(app_env='test', database_url=url, session_secret='browser-fixture-only-secret-32-characters')
    app=create_app(settings)
    with app.state.sessions.begin() as db:
        seed_database(db, 'Browser-fixture-only-2026!')
    (folder/'browser-active.json').write_text(json.dumps({'database_url':url,'environment':'test'}),encoding='utf-8')
    def transient_export(action,attempt):
        if action=='reports.export' and attempt==1:raise OSError('Test fixture: one transient export failure before commit')
    app.state.workflow_fault=transient_export
    uvicorn.run(app,host='localhost',port=8000,access_log=False)
