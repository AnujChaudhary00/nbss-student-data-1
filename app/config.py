from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    anthropic_api_key: str = ""
    database_url: str = "sqlite:///./newsbrief.db"
    fetch_interval_minutes: int = 60
    max_top_stories: int = 10
    wordpress_url: str = ""
    wordpress_user: str = ""
    wordpress_password: str = ""
    log_level: str = "INFO"

    class Config:
        env_file = ".env"

settings = Settings()
