from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    DUFFEL_API_TOKEN: str
    DUFFEL_BASE_URL: str = "https://api.duffel.com"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8"
    )


settings = Settings()
