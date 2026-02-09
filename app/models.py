from sqlalchemy import Column, Integer, String, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.database import Base


class Player(Base):
    __tablename__ = "players"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)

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


class Match(Base):
    __tablename__ = "matches"

    id = Column(Integer, primary_key=True, autoincrement=True)
    uuid = Column(String(36), nullable=False, unique=True)
    player1_id = Column(Integer, ForeignKey("players.id"), nullable=False)
    player2_id = Column(Integer, ForeignKey("players.id"), nullable=False)
    winner_id = Column(Integer, ForeignKey("players.id"), nullable=True)
    score = Column(JSON, nullable=False)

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
