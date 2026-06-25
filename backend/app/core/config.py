from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "RestaurantOps Agent"
    app_env: str = "development"
    database_url: str = "sqlite:///./restaurant_ops.db"
    api_base_url: str = "http://localhost:8000"
    openai_api_key: str = ""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
