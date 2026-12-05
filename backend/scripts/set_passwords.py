"""Local-owner password setup, restricted to the recognized synthetic database."""
import getpass
from uuid import uuid4

from sqlalchemy import select

from app.auth.security import password_hasher
from app.core.config import Settings
from app.db.database import make_engine, session_factory
from app.db.models import AuditLog, DemoMetadata, Session, User, utcnow
from app.db.seed import ACCOUNTS, FIXTURE_VERSION


def main():
    settings=Settings()
    if settings.app_env not in ('development','test'):
        raise SystemExit('Local demo password setup is forbidden in production')
    password=getpass.getpass('New local demo password for all seven accounts (12+ characters): ')
    if len(password)<12 or password!=getpass.getpass('Confirm password: '):
        raise SystemExit('Password must match and contain at least 12 characters')
    engine=make_engine(settings.database_url)
    with session_factory(engine).begin() as db:
        marker=db.get(DemoMetadata,'fixture_version')
        if not marker or marker.value!=FIXTURE_VERSION:
            raise SystemExit('Refusing to modify an unrecognized/non-demo database')
        for username, _, _ in ACCOUNTS:
            user=db.scalar(select(User).where(User.email==username+'@webintent.example'))
            if user is None:
                raise SystemExit('Expected demo account missing; transaction aborted')
            user.password_hash=password_hasher.hash(password)
        for session in db.scalars(select(Session).where(Session.revoked_at.is_(None))):
            session.revoked_at=utcnow()
        db.add(AuditLog(action='local_demo.password_setup',outcome='succeeded',correlation_id=str(uuid4()),detail='Local owner updated demo accounts; sessions revoked'))
    engine.dispose()
    print('Demo passwords updated and existing sessions revoked. No business records changed.')


if __name__=='__main__':
    main()
