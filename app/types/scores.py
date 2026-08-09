from typing import Any
from sqlalchemy.types import TypeDecorator, JSON
from app.schemas import SMatchScore

class PydanticJSON(TypeDecorator):
    impl = JSON
    cache_ok = True

    def process_bind_param(self, value: Any, dialect: Any) -> Any:
        if value is None:
            return None
        if hasattr(value, "model_dump"):
            return value.model_dump()
        return value

    def process_result_value(self, value: Any, dialect: Any) -> SMatchScore | None:
        if value is None:
            return None
        return SMatchScore.model_validate(value)
