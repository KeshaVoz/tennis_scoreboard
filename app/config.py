from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict

class DBConfig(BaseModel):
    HOST: str
    PORT: int
    NAME: str
    USER: str
    PASSWORD: str
    URL: str

class Settings(BaseSettings):
    db: DBConfig

    allowed_origins: list[str]

    model_config = SettingsConfigDict(
        env_file='.env',
        env_nested_delimiter="__"
    )


settings = Settings()


