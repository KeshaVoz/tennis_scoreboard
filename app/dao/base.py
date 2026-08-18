from typing import Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy import select, insert


class BaseDAO:
    model = None

    def __init__(self, session: AsyncSession):
        self.session = session

    async def add(self, **data: Any) -> Any:
        stmt = insert(self.model).values(**data).returning(self.model)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def find_one_or_none(self, with_relations: list[str] | None = None, **filter_by: Any) -> Any | None:
        stmt = select(self.model)

        if with_relations:
            stmt = stmt.options(*[selectinload(getattr(self.model, rel)) for rel in with_relations])

        if filter_by:
            stmt = stmt.filter_by(**filter_by)

        result = await self.session.execute(stmt)
        return result.unique().scalar_one_or_none()

