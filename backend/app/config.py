from pydantic_settings import BaseSettings
from functools import lru_cache
import uuid


class Settings(BaseSettings):
    database_url: str = "postgresql://still:still@localhost:5432/still"
    tmdb_api_key: str = ""
    tmdb_base_url: str = "https://api.themoviedb.org/3"
    tmdb_image_base_url: str = "https://image.tmdb.org/t/p"
    environment: str = "development"
    cors_origins: str = "http://localhost:3000"
    demo_user_id: str = "00000000-0000-0000-0000-000000000001"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

    @property
    def demo_user_uuid(self) -> uuid.UUID:
        return uuid.UUID(self.demo_user_id)

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",")]


@lru_cache
def get_settings() -> Settings:
    return Settings()
