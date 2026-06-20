from pydantic import BaseModel, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class _ClickHouseSettings(BaseModel):
    host: str = "localhost"
    port: int = 9000
    http_port: int = 8123
    user: str = "default"
    password: SecretStr
    database: str = "default"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        case_sensitive=False,
        env_nested_delimiter="__",
        env_prefix="MY_APP__",
        env_file=[".env.example", ".env"],
    )

    clickhouse: _ClickHouseSettings


settings = Settings()
