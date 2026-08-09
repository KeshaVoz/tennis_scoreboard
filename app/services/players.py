import logging
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import status
from app.dao import PlayerDAO
from app.exceptions import AppServiceException
from app.models import Player
from app.schemas import SPlayerCreatedResponse


logger = logging.getLogger(__name__)

class PlayerService:
    def __init__(self, session: AsyncSession):
        self.dao = PlayerDAO(session=session)

    async def get_or_create_player(self, player_name: str) -> Player:
        if not player_name or not player_name.strip():
            logger.warning("Player validation failed! Raw input: %s", player_name)
            raise AppServiceException(status_code=status.HTTP_400_BAD_REQUEST, message="Player name cannot be empty.")

        player = await self.dao.find_one_or_none(name=player_name)

        if not player:
            logger.info("Creating new player: %s", player_name)
            player = await self.dao.add(name=player_name)
        else:
            logger.info("Player is found. ID: %s, name: %s", player.id, player.name)
            
        return SPlayerCreatedResponse.model_validate(player)