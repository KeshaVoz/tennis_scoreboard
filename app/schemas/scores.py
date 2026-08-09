from typing import Literal
from pydantic import BaseModel


class SPlayerScore(BaseModel):
    sets: int = 0
    games: int = 0
    points: int | Literal["AD"] = 0


class SMatchScore(BaseModel):
    player1_score: SPlayerScore = SPlayerScore()
    player2_score: SPlayerScore = SPlayerScore()
    is_tiebreak: bool = False