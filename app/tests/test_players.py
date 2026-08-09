from httpx import AsyncClient
import pytest


@pytest.mark.parametrize(
        "invalid_form_data, expected_message", [
            (
                {"player1_name": "John", "player2_name": "John"},
                "Players must have different names",
            ),
            (
                {"player1_name": "", "player2_name": "John"},
                "Field required.",
            ),
            (
                {"player1_name": "John", "player2_name": "   "},
                "String should have at least 1 character.",
            ),            
        ],
        ids=[
            "equal_names_pydantic_validation_html", "empty_name_fastapi_parser_html", "whitespace_name_pydantic_validation_html",
        ]
)
@pytest.mark.anyio
async def test_create_new_match_with_invalid_players_names_html(
    client: AsyncClient,
    invalid_form_data: dict,
    expected_message: str,
):
    headers = {"Accept": "text/html"}
    response = await client.post("/new-match", data=invalid_form_data, headers=headers)

    assert response.status_code == 422

    assert "text/html" in response.headers["content-type"]
    assert expected_message in response.text


@pytest.mark.parametrize(
        "invalid_form_data, expected_message", [
            (
                {"player1_name": "John", "player2_name": "John"},
                "Players must have different names",
            ),
            (
                {"player1_name": "", "player2_name": "John"},
                "Invalid data provided in field 'player1_name': Field required.",
            ),
            (
                {"player1_name": "John", "player2_name": "   "},
                "Invalid data provided in field 'player2_name': String should have at least 1 character.",
            ),          
        ],
        ids=[
            "equal_names_pydantic_validation_json", "empty_name_fastapi_parser_json", "whitespace_name_pydantic_validation_json",
        ]
)
@pytest.mark.anyio
async def test_create_new_match_with_invalid_players_names_json(
    client: AsyncClient,
    invalid_form_data: dict,
    expected_message: str,
):
    response = await client.post("/new-match", data=invalid_form_data)

    assert response.status_code == 422

    response_json = response.json()
    assert "message" in response_json
    assert response_json["message"] == expected_message
