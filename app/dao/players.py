from app.dao.base import BaseDAO
from app.models import Player


class PlayerDAO(BaseDAO):
    model = Player