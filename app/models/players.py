import uuid
from sqlalchemy import UUID, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class Player(Base):
    __tablename__ = "players"

    id: Mapped[uuid.UUID] = mapped_column(UUID, primary_key=True, index=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String, index=True, nullable=False, unique=True) 

    matches_as_player1 = relationship(
        "Match",
        foreign_keys="Match.player1_id",
        back_populates="player1",
    )
    matches_as_player2 = relationship(
        "Match",
        foreign_keys="Match.player2_id",
        back_populates="player2",
    )
    matches_won = relationship(
        "Match",
        foreign_keys="Match.winner_id",
        back_populates="winner",
    )