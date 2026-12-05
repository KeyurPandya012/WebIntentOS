import json
import logging
import time
from contextlib import asynccontextmanager
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.api import auth, business, workflows, workspace
from app.core.config import Settings
from app.db.database import make_engine, session_factory
from app.schemas.contracts import HealthOutput

logger = logging.getLogger('webintentos')
logging.basicConfig(level=logging.INFO, format='%(message)s')


def create_app(settings: Settings | None = None):
    settings = settings or Settings()
    engine = make_engine(settings.database_url)

    @asynccontextmanager
    async def lifespan(app):
        logger.info(json.dumps({'event': 'startup', 'environment': settings.app_env}))
        yield
        engine.dispose()
        logger.info(json.dumps({'event': 'shutdown'}))

    app = FastAPI(title='WebIntentOS', version='0.1.0', lifespan=lifespan,
                  docs_url=None if settings.app_env == 'production' else '/docs')
    app.state.settings = settings
    app.state.engine = engine
    app.state.sessions = session_factory(engine)
    app.state.throttle = auth.LoginThrottle()
    app.add_middleware(CORSMiddleware, allow_origins=[settings.frontend_origin], allow_credentials=True,
                       allow_methods=['GET', 'POST'], allow_headers=['Content-Type', 'X-CSRF-Token'], expose_headers=['X-Request-ID'])

    def error(request, status, message, code=None, fields=None, headers=None):
        return JSONResponse(status_code=status, content={'code': code or f'HTTP_{status}', 'message': message,
                            'field_errors': fields or [], 'correlation_id': getattr(request.state, 'correlation_id', '')}, headers=headers)

    @app.exception_handler(StarletteHTTPException)
    async def http_error(request, exc):
        return error(request, exc.status_code, str(exc.detail), headers=exc.headers)

    @app.exception_handler(RequestValidationError)
    async def validation_error(request, exc):
        # Never echo invalid input values (especially password fields).
        return error(request, 422, 'Invalid request', fields=[{'field': '.'.join(map(str, e['loc'])), 'message': e['msg']} for e in exc.errors()])

    @app.middleware('http')
    async def instrumentation(request: Request, call_next):
        request.state.correlation_id = str(uuid4())
        start = time.monotonic()
        if request.method in {'POST', 'PUT', 'PATCH', 'DELETE'} and int(request.headers.get('content-length', '0') or '0') > 16384:
            response = error(request, 413, 'Request too large')
        else:
            try:
                response = await call_next(request)
            except Exception as exc:
                logger.error(json.dumps({'event': 'request_error', 'error_type':type(exc).__name__, 'correlation_id': request.state.correlation_id}))
                response = error(request, 500, 'Internal server error')
        response.headers['X-Request-ID'] = request.state.correlation_id
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['Referrer-Policy'] = 'same-origin'
        response.headers['Cache-Control'] = 'no-store'
        logger.info(json.dumps({'event': 'request', 'path': request.url.path, 'method': request.method,
                               'status': response.status_code, 'correlation_id': request.state.correlation_id,
                               'duration_ms': round((time.monotonic() - start) * 1000, 2)}))
        return response

    @app.get('/health', response_model=HealthOutput)
    def health():
        return {'status': 'ok'}

    @app.get('/ready', response_model=HealthOutput)
    def ready():
        try:
            with engine.connect() as connection:
                revision = connection.execute(text('SELECT version_num FROM alembic_version')).scalar()
                if revision != '0002_engine':
                    raise ValueError('Migration required')
                connection.execute(text('SELECT id FROM users LIMIT 1'))
        except Exception:
            raise HTTPException(503, 'Database migration required or database unavailable')
        return {'status': 'ready'}

    app.include_router(auth.router, prefix='/api/v1')
    app.include_router(business.router, prefix='/api/v1')
    app.include_router(workflows.router, prefix='/api/v1')
    app.include_router(workspace.router, prefix='/api/v1')
    return app
