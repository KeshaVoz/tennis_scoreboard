from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, AsyncAttrs
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from app.config import settings


class DatabaseManager:
    def __init__(self, async_url: str):
        self.async_engine = create_async_engine(async_url)
        self.async_session_maker = sessionmaker(
            self.async_engine, class_=AsyncSession, expire_on_commit=False
        )


db_manager = DatabaseManager(async_url=settings.db.URL)

class Base(AsyncAttrs, DeclarativeBase):
    __abstract__ = True