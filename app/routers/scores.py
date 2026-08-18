from typing import Annotated
import uuid
from fastapi import APIRouter, Depends, Form, Query, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from app.services import MatchService


router = APIRouter()

templates = Jinja2Templates(directory="templates")


@router.get("/match-score", response_class=HTMLResponse)
async def get_match_score_page(
    request: Request,
    match_id: Annotated[uuid.UUID, Query(alias="uuid")], 
    match_service: MatchService = Depends(),
)-> HTMLResponse:
    current_match = await match_service.get_current_match(match_id=match_id)
    context = {"match": current_match.model_dump(by_alias=True)}

    response = templates.TemplateResponse(request=request, name="match-score.html", context=context)
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    response.headers["Pragma"] = "no-cache"
    return response


@router.post("/match-score", response_class=RedirectResponse)
async def update_match_score(
    match_id: Annotated[uuid.UUID, Query(...,alias="uuid")],
    player_number: Annotated[int, Form(..., alias="player", ge=1, le=2)],
    match_service: MatchService = Depends(),
)-> RedirectResponse:
    is_finished = await match_service.process_match_update(match_id=match_id, player_number=player_number)

    if is_finished:
        return RedirectResponse(url="/matches", status_code=status.HTTP_303_SEE_OTHER)
    return RedirectResponse(url=f"/match-score?uuid={match_id}", status_code=status.HTTP_303_SEE_OTHER)