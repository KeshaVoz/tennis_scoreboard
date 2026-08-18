import logging
import math
import uuid
from fastapi import Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm.attributes import flag_modified
from app.dao import MatchDAO
from app.dependencies import get_db_session
from app.exceptions import AppServiceException
from app.schemas import SMatchCreateForm, SMatchCreatedResponse, SMatchesFinishedResponse, SMatchFinishedResponse, SMatchGoingResponse
from app.services.players import PlayerService
from app.services.scores import ScoreService


logger = logging.getLogger(__name__)


class MatchService:
    def __init__(self, session: AsyncSession = Depends(get_db_session)):
        self.session = session
        self.dao = MatchDAO(session=session)
        self._player_service = None

    @property
    def player_service(self) -> PlayerService:
        if self._player_service is None:
            self._player_service = PlayerService(session=self.session)
        return self._player_service

    
    async def create_match(self, new_match_data: SMatchCreateForm) -> SMatchCreatedResponse:
        logger.info("Creating new match: %s vs %s", new_match_data.player1_name, new_match_data.player2_name)

        player1, player2 = [await self.player_service.get_or_create_player(player_name=name) for name in (new_match_data.player1_name, new_match_data.player2_name)]
        new_match = await self.dao.add(player1_id=player1.player_id, player2_id=player2.player_id)

        await self.session.commit()

        logger.info("Match successfully created with ID: %s", new_match.id)
        return SMatchCreatedResponse.model_validate(new_match)
    
    async def get_current_match(self, match_id: uuid.UUID) -> SMatchGoingResponse:
        logger.info("Looking for unfinished match with ID: %s", match_id)
        current_match = await self.dao.find_one_or_none(id=match_id, with_relations=["player1", "player2"])
        
        if not current_match:
            logger.warning("Fail to find match with ID: %s", match_id)
            raise AppServiceException(status_code=status.HTTP_404_NOT_FOUND, message="No match found.")

        if current_match.winner_id is not None:
            logger.warning("Attempt to play finished match: %s", match_id)
            raise AppServiceException(status_code=status.HTTP_400_BAD_REQUEST, message="Match already finished.")

        logger.info("Unfinished match is found with ID: %s", match_id)
        return SMatchGoingResponse.model_validate(current_match)
    
    async def process_match_update(self, match_id: uuid.UUID, player_number: int) -> bool:
        logger.info("Processing score update for match %s. Point winner: player %s", match_id, player_number)

        if player_number not in (1, 2):
            logger.warning("Invalid player number: %s", player_number)
            raise AppServiceException(status_code=status.HTTP_400_BAD_REQUEST, message="Invalid player number.")
        
        current_match = await self.dao.find_one_or_none(id=match_id)

        if not current_match:
            logger.warning("Fail to find match with ID: %s", match_id)
            raise AppServiceException(status_code=status.HTTP_404_NOT_FOUND, message="No match found.")
        
        if current_match.winner_id is not None:
            logger.warning("Attempt to play finished match: %s", match_id)
            raise AppServiceException(status_code=status.HTTP_400_BAD_REQUEST, message="Match already finished.")

        point_winner = f"player{player_number}"
        calculator = ScoreService(current_score=current_match.score, point_winner=point_winner)

        logger.info("Calculating score in match %s. Point winner: player %s", match_id, player_number)
        is_match_won = calculator.add_point()

        if is_match_won:
            logger.info("Match %s is finished. Winner: player %s", match_id, player_number)
            current_match.winner_id = current_match.player1_id if player_number == 1 else current_match.player2_id

        flag_modified(current_match, "score")
        await self.session.commit()

        return is_match_won
    
    async def get_filtered_matches(self, page: int, filter_by_player_name: str, limit_on_page: int = 10) -> SMatchesFinishedResponse:
        matches_models, total_count = await self.dao.get_filtered_matches(limit_on_page=limit_on_page, page=page, filter_by_player_name=filter_by_player_name)

        matches = [SMatchFinishedResponse.model_validate(match) for match in matches_models]
        total_pages = math.ceil(total_count/limit_on_page) if total_count > 0 else 0

        if total_count > 0 and page > total_pages:
            logger.warning("Attempt to access invalid page: %s", page)
            raise AppServiceException(status_code=status.HTTP_400_BAD_REQUEST, message="Requested page is off the limit.")


        return SMatchesFinishedResponse(
            matches=matches,
            current_page=page if total_count > 0 else 1,
            total_pages=max(1, total_pages),
            filter_name=filter_by_player_name
        )
