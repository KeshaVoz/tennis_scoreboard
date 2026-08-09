from typing import Annotated, Literal, Self
from fastapi import Form
from fastapi.exceptions import RequestValidationError
from pydantic import AliasPath, BaseModel, ConfigDict, Field, StringConstraints, ValidationError, model_validator
from pydantic_core import PydanticCustomError
import uuid


class SMatchCreateForm(BaseModel):
    player1_name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    player2_name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]

    @classmethod
    def as_form(
        cls,
        player1_name: str = Form(...),
        player2_name: str = Form(...)
    ) -> Self:
        try:
            return cls.model_validate(
                {"player1_name":player1_name,
                "player2_name":player2_name}
            )
        except ValidationError as e:
            raise RequestValidationError(e.errors())

    @model_validator(mode="after")
    def verify_players_names(self) -> Self:
        if self.player1_name == self.player2_name:
            raise PydanticCustomError(
                "players_equal_names",
                "Players must have different names"
            )
        return self


class SMatchCreatedResponse(BaseModel):
    match_id: uuid.UUID = Field(validation_alias="id")

    model_config = ConfigDict(from_attributes=True)


class SMatchGoingResponse(BaseModel):
    match_id: uuid.UUID = Field(validation_alias="id", serialization_alias="uuid")
    player1_name: str = Field(validation_alias=AliasPath("player1", "name"))
    player2_name: str = Field(validation_alias=AliasPath("player2", "name"))
    player1_sets: int = Field(validation_alias=AliasPath("score", "player1_score", "sets"), serialization_alias="sets1")
    player1_games: int = Field(validation_alias=AliasPath("score", "player1_score", "games"), serialization_alias="games1")
    player1_points: int | Literal["AD"] = Field(validation_alias=AliasPath("score", "player1_score", "points"), serialization_alias="points1")
    player2_sets: int = Field(validation_alias=AliasPath("score", "player2_score", "sets"), serialization_alias="sets2")
    player2_games: int = Field(validation_alias=AliasPath("score", "player2_score", "games"), serialization_alias="games2")
    player2_points: int | Literal["AD"] = Field(validation_alias=AliasPath("score", "player2_score", "points"), serialization_alias="points2")

    model_config = ConfigDict(from_attributes=True)


class SMatchFinishedResponse(BaseModel):
    player1_name: str = Field(validation_alias=AliasPath("player1", "name"))
    player2_name: str = Field(validation_alias=AliasPath("player2", "name"))
    winner_name: str = Field(validation_alias=AliasPath("winner", "name"))

    model_config = ConfigDict(from_attributes=True)


class SMatchesFinishedResponse(BaseModel):
    matches: list[SMatchFinishedResponse]
    current_page: int
    total_pages: int
    filter_name: str | None = None

