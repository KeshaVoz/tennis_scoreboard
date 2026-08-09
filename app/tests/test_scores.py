import pytest
from app.schemas import SMatchScore
from app.services.scores import ScoreService  


@pytest.mark.parametrize(
    "start_points_p1, start_points_p2, point_winner, expected_p1, expected_p2, expected_games_p1, expected_match_won",
    [
        (30, 0, "player1", 40, 0, 0, False),
        
        (40, 15, "player1", 0, 0, 1, False),
        
        (40, 40, "player1", "AD", 40, 0, False),
        
        ("AD", 40, "player2", 40, 40, 0, False),
        
        ("AD", 40, "player1", 0, 0, 1, False),
    ],
    ids=["30_to_40", "win_game_from_40", "get_advantage_ad", "lose_advantage_to_40", "win_game_from_ad"]
)
def test_score_service_calculator(
    start_points_p1, 
    start_points_p2, 
    point_winner, 
    expected_p1, 
    expected_p2, 
    expected_games_p1, 
    expected_match_won
):
    score = SMatchScore()
    score.player1_score.points = start_points_p1
    score.player2_score.points = start_points_p2

    calculator = ScoreService(current_score=score, point_winner=point_winner)
    is_match_won = calculator.add_point()

    assert score.player1_score.points == expected_p1
    assert score.player2_score.points == expected_p2
    assert score.player1_score.games == expected_games_p1
    assert is_match_won == expected_match_won


def test_score_service_tiebreak_flow():
    score = SMatchScore()
    score.player1_score.games = 6
    score.player2_score.games = 6
    score.is_tiebreak = True
    score.player1_score.points = 6
    score.player2_score.points = 5


    calculator = ScoreService(current_score=score, point_winner="player1")
    is_match_won = calculator.add_point()

    assert score.player1_score.sets == 1
    assert score.is_tiebreak is False
    assert score.player1_score.games == 0
    assert score.player2_score.games == 0
    assert score.player1_score.points == 0
    assert score.player2_score.points == 0
    assert is_match_won == False

