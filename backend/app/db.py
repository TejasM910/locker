from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from .config import settings

engine_options = {"pool_pre_ping": True}
if "aivencloud.com" in settings.database_url.lower():
    engine_options["connect_args"] = {"ssl": {"verify_mode": "none"}}

engine = create_async_engine(settings.database_url, **engine_options)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)


async def get_session():
    async with SessionLocal() as session:
        yield session
