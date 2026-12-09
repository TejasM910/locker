import ssl

from sqlalchemy.engine import URL, make_url
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from .config import settings


def normalize_mysql_url(raw_url: str, driver: str) -> URL:
    url = make_url(raw_url)
    if url.get_backend_name() != "mysql":
        raise ValueError("Database URL must use the MySQL backend")
    if url.drivername == "mysql" or (
        driver == "mysql+aiomysql" and url.drivername == "mysql+asyncmy"
    ):
        url = url.set(drivername=driver)
    elif url.drivername != driver:
        raise ValueError(f"Database URL must use the {driver} driver")

    query = dict(url.query)
    ssl_mode = query.pop("ssl-mode", None)
    if ssl_mode is not None and str(ssl_mode).upper() != "REQUIRED":
        raise ValueError("Use ssl-mode=REQUIRED with DATABASE_SSL_CA_FILE for MySQL TLS")
    return url.set(query=query)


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

engine = create_async_engine(
    normalize_mysql_url(settings.database_url, "mysql+aiomysql"),
    **engine_options,
)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)


async def get_session():
    async with SessionLocal() as session:
        yield session
