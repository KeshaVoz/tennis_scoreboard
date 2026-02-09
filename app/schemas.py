from typing import Any, Dict, Optional, List
from pydantic import BaseModel, ConfigDict


class SPlayerCreate(BaseModel):
    name: str


class SPlayerOut(BaseModel):
    id: int
    name: str
    model_config = ConfigDict(from_attributes=True)


class SMatchCreate(BaseModel):
    player1_name: str
    player2_name: str


class SMatchOut(BaseModel):
    uuid: str
    player1_id: int
    player2_id: int
    winner_id: Optional[int] = None
    score: Dict[str, Any]
    
    model_config = ConfigDict(from_attributes=True, extra="ignore")

class SMatchOutWithoutScore(BaseModel):
    uuid: str
    player1_id: int
    player2_id: int
    winner_id: Optional[int] = None
    
    model_config = ConfigDict(from_attributes=True, extra="ignore")
    


class SMatchSearchResult(BaseModel):
    matches: List[SMatchOutWithoutScore]
