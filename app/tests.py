from app.services import TennisScore


def test_initial_score():
    ts = TennisScore()
    s = ts.score
    assert s["sets"] == [{"p1": 0, "p2": 0}]
    assert s["games"] == [{"p1": 0, "p2": 0}]
    assert s["points"] == [{"p1": 0, "p2": 0}]
    assert s["tiebreak"] is None
    assert s["current_set"] == 0
    assert s["current_game"] == 0


def test_point_increases_p1():
    ts = TennisScore()
    ts.update_point(1)
    assert ts.score["points"][0] == {"p1": 1, "p2": 0}


def test_point_increases_p2():
    ts = TennisScore()
    ts.update_point(2)
    assert ts.score["points"][0] == {"p1": 0, "p2": 1}


def test_game_won_by_p1():
    ts = TennisScore()
    for _ in range(4):
        ts.update_point(1)
    assert ts.score["games"][0]["p1"] == 1
    assert ts.score["points"][0] == {"p1": 0, "p2": 0}


def test_game_won_by_p2():
    ts = TennisScore()
    for _ in range(4):
        ts.update_point(2)
    assert ts.score["games"][0]["p2"] == 1
    assert ts.score["points"][0] == {"p1": 0, "p2": 0}


def test_set_won_by_p1():
    ts = TennisScore()
    for _ in range(6):
        ts.update_point(1)
        ts.update_point(1)
        ts.update_point(1)
        ts.update_point(1)
    assert ts.score["sets"][0]["p1"] == 1


def test_set_won_by_p2():
    ts = TennisScore()
    for _ in range(6):
        ts.update_point(2)
        ts.update_point(2)
        ts.update_point(2)
        ts.update_point(2)
    assert ts.score["sets"][0]["p2"] == 1


def test_tiebreak_ends_at_7_with_two_points():
    ts = TennisScore()
    ts.score["tiebreak"] = {"p1": 0, "p2": 0}
    for _ in range(7):
        ts.update_point(1)
    for _ in range(5):
        ts.update_point(2)
    ts.update_point(1)
    assert ts.score["tiebreak"] is None
    assert ts.score["sets"][0]["p1"] == 1


def test_40_40_alternating_points():
    ts = TennisScore()
    for _ in range(3):
        ts.update_point(1)
        ts.update_point(2)
    assert ts.score["points"][0] == {"p1": 3, "p2": 3}
    ts.update_point(1)
    assert ts.score["points"][0] == {"p1": 4, "p2": 3}
    ts.update_point(2)
    assert ts.score["points"][0] == {"p1": 4, "p2": 4}
    ts.update_point(1)
    ts.update_point(1)
    assert ts.score["games"][0]["p1"] == 1
    assert ts.score["points"][0] == {"p1": 0, "p2": 0}
