import os
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+asyncpg://cpms:cpms@postgres:5432/cpms",
)

engine = create_async_engine(DATABASE_URL, echo=False, future=True)
AsyncSessionLocal = sessionmaker(
    bind=engine, expire_on_commit=False, class_=AsyncSession, autoflush=False, autocommit=False
)


async def init_db() -> None:
    # Alembic handles migrations; here we can test connection
    async with engine.begin() as conn:
        await conn.run_sync(lambda connection: None)


async def get_db() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        yield session