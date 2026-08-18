from typing import Annotated
from fastapi import APIRouter, Depends, Query, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from app.schemas import SMatchCreateForm
from app.services import MatchService


router = APIRouter()

templates = Jinja2Templates(directory="templates")


@router.get("/new-match", response_class=HTMLResponse)
async def new_match_page(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(request=request, name="new-match.html")


@router.post("/new-match", response_class=RedirectResponse)
async def create_new_match(
    match_service: MatchService = Depends(),
    new_match_data: SMatchCreateForm = Depends(SMatchCreateForm.as_form)
) -> RedirectResponse:
    new_match = await match_service.create_match(new_match_data=new_match_data)
    redirect_url = f"/match-score?uuid={new_match.match_id}"
    return RedirectResponse(url=redirect_url, status_code=status.HTTP_303_SEE_OTHER)


@router.get("/matches",  response_class=HTMLResponse)
async def get_finished_matches(
    request: Request,
    page: Annotated[int, Query(ge=1)] = 1,
    filter_by_player_name: Annotated[str | None, Query()] = None,
    match_service: MatchService = Depends(),
) -> HTMLResponse:
    page_data = await match_service.get_filtered_matches(page=page, filter_by_player_name=filter_by_player_name, limit_on_page=10)

    context = page_data.model_dump(by_alias=True)
    response = templates.TemplateResponse(request=request, name="matches.html", context=context)
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    response.headers["Pragma"] = "no-cache"
    return response
    