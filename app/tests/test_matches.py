import uuid
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models import Match, Player
from app.schemas import SMatchScore
from app.services import MatchService


@pytest.mark.anyio
async def test_create_new_match_success(client: AsyncClient, session: AsyncSession):
    form_data = {"player1_name": "John", "player2_name": "Jane"}
    response = await client.post("/new-match", data=form_data)

    assert response.status_code == 303
    assert "Location" in response.headers
    assert response.headers["Location"].startswith("/match-score?uuid=")

    result_players = await session.execute(select(Player))
    players = result_players.scalars().all()
    assert len(players) == 2
    assert {p.name for p in players} == {"John", "Jane"}

    result_matches = await session.execute(select(Match))
    match = result_matches.scalar_one_or_none()
    assert match is not None

    players_ids_in_db = {p.id for p in players}
    assert match.player1_id in players_ids_in_db
    assert match.player2_id in players_ids_in_db


@pytest.mark.parametrize(
        "match_id, form_data, expected_message, expected_status", [
            (
                str(uuid.uuid4()),
                {"player": 1},
                "No match found.",
                404,
            ),
            (
                "not-a-uuid",
                {"player": 1},
                "Invalid data provided in field 'query->uuid': Input should be a valid UUID, invalid character: found `n` at 1.",
                422,
            ),
            (
                str(uuid.uuid4()),
                {"player": 3},
                "Invalid data provided in field 'player': Input should be less than or equal to 2.",
                422,
            ),
            (
                str(uuid.uuid4()),
                {"player": 'not-int'},
                "Invalid data provided in field 'player': Input should be a valid integer, unable to parse string as an integer.",
                422,
            ),            
        ],
        ids=[
            "invalid_uuid_response",
            "not_a_uuid_response",
            "invalid_player_number_response",
            "invalid_type_player_number_response"

        ]        
)
@pytest.mark.anyio
async def test_invalid_queryset_for_match_score_post(
    client: AsyncClient,
    match_id: str,
    form_data: int|str,
    expected_message: str,
    expected_status: int,
):
    response = await client.post(f"/match-score?uuid={match_id}", data=form_data)

    assert response.status_code == expected_status

    response_json = response.json()
    assert "message" in response_json
    assert response_json["message"] == expected_message


@pytest.mark.anyio
async def test_update_match_score_success(client: AsyncClient, session: AsyncSession):
    p1 = Player(name="John")
    p2 = Player(name="Jane")
    session.add_all([p1, p2])
    await session.flush()

    initial_score = SMatchScore()

    match_in_db = Match(
        player1_id=p1.id, 
        player2_id=p2.id, 
        score=initial_score,
        winner_id=None
    )
    session.add(match_in_db)
    await session.commit()

    response = await client.post(f"/match-score?uuid={match_in_db.id}", data={"player": 1})

    assert response.status_code == 303
    assert response.headers["Location"] == f"/match-score?uuid={match_in_db.id}"

    await session.flush()
    assert match_in_db.score.player1_score.points == 15
    assert match_in_db.score.player2_score.points == 0
    assert match_in_db.winner_id is None


@pytest.mark.anyio
async def test_update_finished_match(client: AsyncClient, session: AsyncSession):
    p1 = Player(name="John")
    p2 = Player(name="Jane")
    session.add_all([p1, p2])
    await session.flush()

    match_in_db = Match(
        player1_id=p1.id, 
        player2_id=p2.id, 
        score=SMatchScore(),
        winner_id=p1.id
    )
    session.add(match_in_db)
    await session.commit()

    form_data = {"player": 1}
    response = await client.post(f"/match-score?uuid={match_in_db.id}", data=form_data)

    assert response.status_code == 400
    
    response_json = response.json()
    assert "message" in response_json
    assert response_json["message"] == "Match already finished."


async def seed_test_matches_for_filter_match(session: AsyncSession):
    p1_main = Player(name="Main")
    p2 = Player(name="John")
    p3 = Player(name="Jane")
    session.add_all([p1_main, p2, p3])
    await session.flush()

    match_main1 = Match(
            player1_id=p1_main.id, 
            player2_id=p2.id, 
            score=SMatchScore(),
            winner_id=p1_main.id
        )
    match_main2 = Match(
                player1_id=p2.id, 
                player2_id=p1_main.id, 
                score=SMatchScore(),
                winner_id=p2.id
        )
    match_additional = Match(
                player1_id=p2.id, 
                player2_id=p3.id, 
                score=SMatchScore(),
                winner_id=p2.id
            )
    session.add_all([match_main1, match_main2, match_additional])
    return p1_main.name


@pytest.mark.anyio
async def test_get_filtered_matches_by_player_name(session: AsyncSession):
    filter_name = await seed_test_matches_for_filter_match(session)
    match_service = MatchService(session=session)
    page_data = await match_service.get_filtered_matches(page=1, filter_by_player_name=filter_name)

    assert len(page_data.matches) == 2
    for match in page_data.matches:
        assert filter_name in (match.player1_name, match.player2_name)


@pytest.mark.anyio
async def test_get_matches_invalid_page_number_json(client: AsyncClient):
    response = await client.get("/matches?page=0")

    assert response.status_code == 422
    
    response_json = response.json()
    assert "message" in response_json
    assert "Input should be greater than or equal to 1" in response_json["message"]
