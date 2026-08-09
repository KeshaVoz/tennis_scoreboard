from sqlalchemy import func, or_, select
from sqlalchemy.orm import selectinload
from app.dao.base import BaseDAO
from app.models import Match, Player


class MatchDAO(BaseDAO):
    model = Match

    async def get_filtered_matches(self, limit_on_page: int, page: int, filter_by_player_name: str | None) -> tuple[list[Match], int]:
        limit = limit_on_page
        offset = (page - 1) * limit

        stmt = (
            select(self.model)
            .where(self.model.winner_id.isnot(None))
            .options(
                selectinload(self.model.player1),
                selectinload(self.model.player2),
                selectinload(self.model.winner),
            )
            .order_by(self.model.id.desc())
        )

        count_stmt = (
            select(func.count(func.distinct(self.model.id)))
            .where(self.model.winner_id.isnot(None))
        )

        if filter_by_player_name:
            search_pattern = f"%{filter_by_player_name}%"
            join_condition = or_(self.model.player1_id == Player.id, self.model.player2_id == Player.id)

            stmt = (
                stmt.join(Player, join_condition)
                .where(Player.name.ilike(search_pattern))
            )

            count_stmt = (
                count_stmt.join(Player, join_condition)
                .where(Player.name.ilike(search_pattern))
            )

        stmt = stmt.limit(limit).offset(offset)

        result = await self.session.execute(stmt)
        matches = result.unique().scalars().all()

        result_count = await self.session.execute(count_stmt)
        total_count = result_count.scalar_one()
        return list(matches), total_count

