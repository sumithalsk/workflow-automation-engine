from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="WAE_", extra="ignore")

    database_url: str = "sqlite+aiosqlite:///./wae.db"
    rules_path: str = "./rules/default_rules.json"


settings = Settings()
