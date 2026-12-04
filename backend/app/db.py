import ssl

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from .config import settings


def database_ssl_context() -> ssl.SSLContext | None:
    if "aivencloud.com" not in settings.database_url.lower():
        return None
    if not settings.database_ssl_ca_file:
        raise RuntimeError("DATABASE_SSL_CA_FILE is required for Aiven MySQL connections")
    return ssl.create_default_context(cafile=settings.database_ssl_ca_file)


engine_options = {"pool_pre_ping": True}
ssl_context = database_ssl_context()
if ssl_context is not None:
    engine_options["connect_args"] = {"ssl": ssl_context}

engine = create_async_engine(settings.database_url, **engine_options)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)


async def get_session():
    async with SessionLocal() as session:
        yield session
