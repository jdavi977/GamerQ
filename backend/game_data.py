from pydantic import BaseModel


class Game(BaseModel):
    app_id: int
    name: str
    platform: str
    playtime: int  # in minutes
    icon_url: str | None = None
    description: str | None = None
    cover_url: str | None = None
    last_played: int | None = None
    genres: list[str] = []


class Achievement(BaseModel):
    api_name: str
    achieved: int
    unlock_time: int
    name: str | None = None
    description: str | None = None
