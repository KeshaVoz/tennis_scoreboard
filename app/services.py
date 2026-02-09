from typing import Optional
from fastapi import HTTPException
from app.dao import PlayerDAO, MatchDAO
from app.schemas import SMatchOut, SMatchSearchResult


class TennisScore:
    def __init__(self):
        self.score = {
            "sets": [{"p1": 0, "p2": 0}],
            "games": [{"p1": 0, "p2": 0}],
            "points": [{"p1": 0, "p2": 0}],
            "tiebreak": None,
            "current_set": 0,
            "current_game": 0,
        }

    def update_point(self, player: int) -> Optional[int]:
        s = self.score
        sets = s["sets"]
        games = s["games"]
        points = s["points"]
        tiebreak = s["tiebreak"]
        current_set = s["current_set"]
        current_game = s["current_game"]

        if tiebreak is not None:
            tiebreak[f"p{player}"] += 1
            p1 = tiebreak["p1"]
            p2 = tiebreak["p2"]
            if p1 >= 7 and p1 - p2 >= 2:
                sets[current_set]["p1"] += 1
                s["tiebreak"] = None
                return self._check_match_winner()
            
            if p2 >= 7 and p2 - p1 >= 2:
                sets[current_set]["p2"] += 1
                s["tiebreak"] = None
                return self._check_match_winner()
            return None

        points[current_game][f"p{player}"] += 1
        p1 = points[current_game]["p1"]
        p2 = points[current_game]["p2"]
        if p1 >= 4 and p1 - p2 >= 2:
            games[current_game]["p1"] += 1
            self._reset_point(current_game)
            return self._check_game_winner()
   
        if p2 >= 4 and p2 - p1 >= 2:
            games[current_game]["p2"] += 1
            self._reset_point(current_game)
            return self._check_game_winner()

        return None

    def _reset_point(self, game_idx: int):
        self.score["points"][game_idx] = {"p1": 0, "p2": 0}

    def _check_game_winner(self) -> Optional[int]:
        s = self.score
        games = s["games"]
        current_game = s["current_game"]
        p1 = games[current_game]["p1"]
        p2 = games[current_game]["p2"]
        if p1 >= 6 and p1 - p2 >= 2:
            s["sets"][s["current_set"]]["p1"] += 1
            s["current_game"] += 1
            games.append({"p1": 0, "p2": 0})
            s["points"].append({"p1": 0, "p2": 0})
            return self._check_set_winner()
        
        if p2 >= 6 and p2 - p1 >= 2:
            s["sets"][s["current_set"]]["p2"] += 1
            s["current_game"] += 1
            games.append({"p1": 0, "p2": 0})
            s["points"].append({"p1": 0, "p2": 0})
            return self._check_set_winner()

        if p1 == 6 and p2 == 6:
            s["tiebreak"] = {"p1": 0, "p2": 0}

        return None

    def _check_set_winner(self) -> Optional[int]:
        s = self.score
        current_set = s["current_set"]
        sets = s["sets"]
        p1 = sets[current_set]["p1"]
        p2 = sets[current_set]["p2"]
        if p1 >= 6 and p1 - p2 >= 2:
            s["current_set"] += 1
            sets.append({"p1": 0, "p2": 0})
            return self._check_match_winner()
        
        if p2 >= 6 and p2 - p1 >= 2:
            s["current_set"] += 1
            sets.append({"p1": 0, "p2": 0})
            return self._check_match_winner()

        if p1 == 6 and p2 == 6:
            s["tiebreak"] = {"p1": 0, "p2": 0}

        return None

    def _check_match_winner(self) -> Optional[int]:
        s = self.score
        sets = s["sets"]
        p1_sets = sum(1 for st in sets if st["p1"] > st["p2"])
        p2_sets = sum(1 for st in sets if st["p2"] > st["p1"])
        if p1_sets >= 2:
            return 1
        if p2_sets >= 2:
            return 2
        
        return None


class PlayerService:
    @staticmethod
    async def get_or_create_player(name: str):
        player = await PlayerDAO.find_one_or_none(name=name)
        if player is None:
            player = await PlayerDAO.add(name=name)

        return player


class MatchService:
    @staticmethod
    async def create_match(player1_name: str, player2_name: str, uuid: str) -> SMatchOut:
        p1 = await PlayerService.get_or_create_player(player1_name)
        p2 = await PlayerService.get_or_create_player(player2_name)
        score = TennisScore().score
        match = await MatchDAO.add(
            uuid=uuid,
            player1_id=p1.id,
            player2_id=p2.id,
            winner_id=None,
            score=score,
        )
        return SMatchOut.model_validate(match)

    @staticmethod
    async def get_match_by_uuid(uuid: str) -> Optional[SMatchOut]:
        match = await MatchDAO.find_one_or_none(uuid=uuid)
        if match is None:
            return None
        
        return SMatchOut.model_validate(match)

    @staticmethod
    async def update_match_score(uuid: str, player: int) -> Optional[SMatchOut]:
        match = await MatchDAO.find_one_or_none(uuid=uuid)
        if match is None:
            return None

        if match.winner_id is not None:
            raise HTTPException(status_code=400, detail="Match already finished")

        ts = TennisScore()
        ts.score = match.score  
        winner = ts.update_point(player)
        update_data = {"score": ts.score}
        if winner is not None:
            update_data["winner_id"] = match.player1_id if winner == 1 else match.player2_id

        await MatchDAO.update(filter_by={"uuid": uuid}, update_data=update_data)
        updated = await MatchDAO.find_one_or_none(uuid=uuid)
        return SMatchOut.model_validate(updated) if updated else None

    @staticmethod
    async def search_matches(filter_by_player_name: Optional[str] = None) -> SMatchSearchResult:
        if filter_by_player_name:
            matches = await MatchDAO.find_by_player_name(filter_by_player_name)
        else:
            matches = await MatchDAO.find_all()

        out_matches = [SMatchOut.model_validate(m) for m in matches]
        return SMatchSearchResult(matches=out_matches)
