from alembic import context
from sqlalchemy import create_engine

from app.config import settings
from app.db import database_ssl_context, normalize_mysql_url
from app.models import Base

target_metadata = Base.metadata


def run_migrations_online():
    connect_args = {}
    ssl_context = database_ssl_context()
    if ssl_context is not None:
        connect_args["ssl"] = ssl_context
    engine = create_engine(
        normalize_mysql_url(settings.sync_database_url, "mysql+pymysql"),
        connect_args=connect_args,
    )
    with engine.connect() as conn:
        context.configure(connection=conn, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


run_migrations_online()
