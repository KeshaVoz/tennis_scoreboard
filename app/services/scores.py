from enum import StrEnum, auto
from types import MappingProxyType
from app.schemas import SMatchScore


class GameState(StrEnum):
    TIEBREAK = auto()        
    STANDARD = auto()       
    FORTY_POINTS = auto()
    ADVANTAGE = auto() 


class ScoreService:
    POINTS_FLOW = MappingProxyType({0: 15, 15: 30, 30: 40})

    def __init__(self, current_score: SMatchScore, point_winner: str):
        self.score = current_score
        self.winner_score = getattr(self.score, f"{point_winner}_score")
        self.loser_score = getattr(self.score, "player2_score" if point_winner == "player1" else "player1_score")


    def add_point(self) -> bool:
        game_state = self._define_game_state()
        match game_state:
            case GameState.TIEBREAK:
                return self._process_tiebreak_point()
            case GameState.STANDARD:
                self.winner_score.points = self.POINTS_FLOW[self.winner_score.points]
                return False
            case GameState.FORTY_POINTS:
                return self._process_forty_points()
            case GameState.ADVANTAGE:
                return self._award_game()
        return False

    def _define_game_state(self) -> GameState:
        if self.score.is_tiebreak:
            return GameState.TIEBREAK
        if self.winner_score.points in self.POINTS_FLOW:
            return GameState.STANDARD
        if self.winner_score.points == 40:
            return GameState.FORTY_POINTS
        if self.winner_score.points == "AD":
            return GameState.ADVANTAGE
        
        raise ValueError(f"Unknow score state: {self.winner_score.points}")

    def _process_tiebreak_point(self) -> bool:
        self.winner_score.points += 1

        if self.winner_score.points >= 7 and (self.winner_score.points - self.loser_score.points) >= 2:
            return self._award_set(is_from_tiebreak=True)
        return False

    def _process_forty_points(self) -> bool:
        if self.loser_score.points == 40:
            self.winner_score.points = "AD"
        elif self.loser_score.points == "AD":
            self.loser_score.points = 40
        else:
            return self._award_game()
        return False

    def _award_game(self) -> bool:
        self.winner_score.games += 1
        self.winner_score.points = 0
        self.loser_score.points = 0

        if self.winner_score.games == 6 and self.loser_score.games == 6:
            self.score.is_tiebreak = True
            return False

        if self.winner_score.games >= 6 and (self.winner_score.games - self.loser_score.games) >= 2:
            return self._award_set()

        return False

    def _award_set(self, is_from_tiebreak: bool = False) -> bool:
        self.winner_score.sets += 1

        if is_from_tiebreak:
            self.score.is_tiebreak = False

        if self.winner_score.sets == 2:
            return True

        self.winner_score.games = 0
        self.loser_score.games = 0
        self.winner_score.points = 0
        self.loser_score.points = 0
        return False