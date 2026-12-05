import secrets
import time
from collections import defaultdict, deque
from datetime import timedelta
from threading import Lock

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy import select

from app.auth.dependencies import Actor, current_actor, database, require_csrf
from app.auth.security import DUMMY_HASH, csrf_token, digest, password_hasher, verify_password
from app.db.models import AuditLog, Role, Session, User, utcnow
from app.schemas.contracts import LoginInput, UserOutput

router = APIRouter(prefix='/auth', tags=['Authentication'])


class LoginThrottle:
    """Bounded process-local limiter; one process is the supported MVP boundary."""
    def __init__(self):
        self.events = defaultdict(deque)
        self.lock = Lock()

    def check(self, account, ip):
        now = time.monotonic()
        with self.lock:
            for key in list(self.events):
                while self.events[key] and self.events[key][0] <= now - 60:
                    self.events[key].popleft()
                if not self.events[key]:
                    del self.events[key]
            keys = [('account', account), ('ip', ip)]
            if len(self.events) > 5000 or any(len(self.events[k]) >= (5 if k[0] == 'account' else 20) for k in keys):
                raise HTTPException(429, 'Too many login attempts; retry in one minute', headers={'Retry-After': '60'})
            for k in keys:
                self.events[k].append(now)


@router.post('/login', response_model=UserOutput)
def login(body: LoginInput, request: Request, response: Response, db=Depends(database)):
    settings = request.app.state.settings
    if request.headers.get('origin') != settings.frontend_origin:
        raise HTTPException(403, 'Login requires the configured frontend origin')
    email = body.email.strip().lower()
    request.app.state.throttle.check(email, request.client.host if request.client else 'unknown')
    user = db.scalar(select(User).where(User.email == email))
    valid = verify_password(user.password_hash if user else DUMMY_HASH, body.password)
    if not user or not valid or not user.active:
        db.add(AuditLog(action='auth.login', outcome='rejected', actor_id=None,
                        correlation_id=request.state.correlation_id, detail='Invalid credentials'))
        db.commit()
        raise HTTPException(401, 'Invalid email or password')
    role = db.get(Role, user.role_id)
    raw = secrets.token_urlsafe(32)
    old = request.cookies.get('webintent_session')
    if old:
        previous = db.scalar(select(Session).where(Session.token_hash == digest(old), Session.user_id == user.id))
        if previous:
            previous.revoked_at = utcnow()
    if password_hasher.check_needs_rehash(user.password_hash):
        user.password_hash = password_hasher.hash(body.password)
    session = Session(user_id=user.id, token_hash=digest(raw), expires_at=utcnow() + timedelta(seconds=settings.session_ttl_seconds))
    db.add(session)
    db.add(AuditLog(actor_id=user.id, action='auth.login', outcome='succeeded', correlation_id=request.state.correlation_id))
    db.commit()
    response.set_cookie('webintent_session', raw, max_age=settings.session_ttl_seconds,
                        httponly=True, secure=settings.cookie_secure, samesite='lax', path='/')
    return Actor(user, role, session, csrf_token(raw, settings.session_secret.get_secret_value())).output()


@router.get('/me', response_model=UserOutput)
def me(actor=Depends(current_actor)):
    return actor.output()


@router.post('/logout', status_code=204)
def logout(request: Request, response: Response, actor=Depends(require_csrf), db=Depends(database)):
    actor.session.revoked_at = utcnow()
    db.add(AuditLog(actor_id=actor.user.id, action='auth.logout', outcome='succeeded', correlation_id=request.state.correlation_id))
    db.commit()
    response.delete_cookie('webintent_session', path='/', secure=request.app.state.settings.cookie_secure, httponly=True, samesite='lax')
