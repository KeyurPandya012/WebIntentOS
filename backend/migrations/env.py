from alembic import context
from app.core.config import Settings
from app.db.database import make_engine
from app.db.models import Base

config = context.config
url = config.attributes.get('database_url') or Settings().database_url
if context.is_offline_mode():
    context.configure(url=url, target_metadata=Base.metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()
else:
    engine = make_engine(url)
    with engine.connect() as connection:
        # sqlite3 legacy mode does not begin transactions for DDL automatically.
        # Explicit BEGIN makes a failed schema upgrade rollback as a unit.
        connection.exec_driver_sql('BEGIN IMMEDIATE')
        context.configure(connection=connection, target_metadata=Base.metadata, render_as_batch=True)
        with context.begin_transaction():
            context.run_migrations()
        connection.commit()
    engine.dispose()
