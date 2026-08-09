from typing import AsyncGenerator
import asyncpg
import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy import make_url
from sqlalchemy.ext.asyncio import AsyncSession
from app.main import app
from app.config import settings
from app.database import Base, DatabaseManager
from app.dependencies.database import get_db_session


TEST_DB_URL = settings.db.URL + "_test"
test_db_manager = DatabaseManager(async_url=TEST_DB_URL)


@pytest.fixture(scope="session")
def anyio_backend():
    return "asyncio"


@pytest.fixture(scope="session", autouse=True)
async def init_db():
    url = make_url(TEST_DB_URL)
    
    system_conn = await asyncpg.connect(
        user=url.username,
        password=url.password,
        host=url.host,
        port=url.port,
        database="postgres"
    )
    try:
        db_exists = await system_conn.fetchval(
            f"SELECT 1 FROM pg_database WHERE datname = '{url.database}'"
        )
        if not db_exists:
            await system_conn.execute(f"CREATE DATABASE {url.database}")
    finally:
        await system_conn.close()

    async with test_db_manager.async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_db_manager.async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture(scope="function")
async def session() -> AsyncGenerator[AsyncSession, None]:
    async with test_db_manager.async_engine.connect() as connection:
        transaction = await connection.begin()
        async with AsyncSession(bind=connection, expire_on_commit=False) as test_session:
            yield test_session
        await transaction.rollback()


@pytest.fixture(scope="function")
async def override_db(session: AsyncSession):
    async def _mock_get_db_session() -> AsyncGenerator[AsyncSession, None]:
        yield session

    app.dependency_overrides[get_db_session] = _mock_get_db_session
    yield
    app.dependency_overrides.clear()


@pytest.fixture(scope="function")
async def client(override_db):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
         yield ac
