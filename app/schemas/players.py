import uuid
from pydantic import BaseModel, ConfigDict, Field


class SPlayerCreate(BaseModel):
    name: str


class SPlayerCreatedResponse(BaseModel):
    player_id: uuid.UUID = Field(validation_alias=("id"))

    model_config = ConfigDict(from_attributes=True)
