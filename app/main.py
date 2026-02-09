import uuid
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import RedirectResponse
from typing import Optional
from app.schemas import SMatchCreate, SMatchOut, SMatchSearchResult
from app.services import MatchService


app = FastAPI(title="Tennis Scoreboard")


@app.post("/new-match")
async def create_new_match(match: SMatchCreate):
    uuid_str = str(uuid.uuid4())
    result = await MatchService.create_match(player1_name=match.player1_name, player2_name=match.player2_name, uuid=uuid_str)
    redirect_url = f"/match-score?uuid={result.uuid}"
    return RedirectResponse(url=redirect_url, status_code=303)


@app.get("/match-score", response_model=SMatchOut)
async def get_match_score(uuid: str = Query(...)):
    result = await MatchService.get_match_by_uuid(uuid)
    if result is None:
        raise HTTPException(status_code=404, detail="Match not found")
    return result


@app.post("/match-score", response_model=SMatchOut)
async def update_match_score(uuid: str = Query(...), player: int = Query(..., ge=1, le=2)):
    result = await MatchService.update_match_score(uuid=uuid, player=player)
    if result is None:
        raise HTTPException(status_code=404, detail="Match not found")
    return result


@app.get("/matches", response_model=SMatchSearchResult)
async def get_finished_matches(filter_by_player_name: Optional[str] = Query(None)):
    result = await MatchService.search_matches(filter_by_player_name=filter_by_player_name)
    return result


@app.get("/")
def root():
    return {"message": "Root"}
