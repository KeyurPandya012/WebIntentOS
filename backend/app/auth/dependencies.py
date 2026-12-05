import hmac
from dataclasses import dataclass

from fastapi import Depends, HTTPException, Request
from sqlalchemy import select

from app.auth.policy import PERMISSIONS, allowed
from app.auth.security import csrf_token, digest
from app.db.models import AuditLog, Role, Session, User, utcnow


def database(request: Request):
    with request.app.state.sessions() as db:
        yield db


@dataclass
class Actor:
    user: User
    role: Role
    session: Session
    csrf: str

    def output(self):
        return {'id': self.user.id, 'name': self.user.name, 'email': self.user.email,
                'role': self.role.code, 'role_label': self.role.display_name,
                'permissions': sorted(PERMISSIONS[self.role.code]), 'csrf_token': self.csrf}


def current_actor(request: Request, db=Depends(database)):
    raw = request.cookies.get('webintent_session', '')
    row = db.execute(select(Session, User, Role).join(User, Session.user_id == User.id)
                     .join(Role, User.role_id == Role.id).where(Session.token_hash == digest(raw))).first() if raw else None
    if not row or row.Session.revoked_at or row.Session.expires_at <= utcnow() or not row.User.active:
        raise HTTPException(401, 'Authentication required')
    return Actor(row.User, row.Role, row.Session,
                 csrf_token(raw, request.app.state.settings.session_secret.get_secret_value()))


def require(permission):
    def check(request: Request, actor=Depends(current_actor), db=Depends(database)):
        if not allowed(actor.role.code, permission):
            db.add(AuditLog(actor_id=actor.user.id, action=permission, outcome='denied',
                            correlation_id=request.state.correlation_id, detail='Role permission rejected'))
            db.commit()
            raise HTTPException(403, 'Permission denied')
        return actor
    return check


def require_csrf(request: Request, actor=Depends(current_actor)):
    origin = request.headers.get('origin')
    token = request.headers.get('x-csrf-token', '')
    if origin != request.app.state.settings.frontend_origin or not hmac.compare_digest(token, actor.csrf):
        raise HTTPException(403, 'Invalid origin or CSRF token')
    return actor
