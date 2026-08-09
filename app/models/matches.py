import uuid
from sqlalchemy import UUID, ForeignKey, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from app.schemas import SMatchScore
from app.types import PydanticJSON


class Match(Base):
    __tablename__ = "matches"

    id: Mapped[uuid.UUID] = mapped_column(UUID, primary_key=True, unique=True, nullable=False, index=True, default=uuid.uuid4)
    player1_id: Mapped[uuid.UUID] = mapped_column(UUID, ForeignKey("players.id"), nullable=False)
    player2_id: Mapped[uuid.UUID] = mapped_column(UUID, ForeignKey("players.id"), nullable=False)
    winner_id: Mapped[uuid.UUID] = mapped_column(UUID, ForeignKey("players.id"), nullable=True)
    score: Mapped[SMatchScore] = mapped_column(PydanticJSON, nullable=False, default=lambda: SMatchScore().model_dump())

    player1 = relationship(
        "Player",
        foreign_keys=[player1_id],
        back_populates="matches_as_player1",
    )
    player2 = relationship(
        "Player",
        foreign_keys=[player2_id],
        back_populates="matches_as_player2",
    )
    winner = relationship(
        "Player",
        foreign_keys=[winner_id],
        back_populates="matches_won",
    )