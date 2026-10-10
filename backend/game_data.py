from pydantic import BaseModel


class Game(BaseModel):
    app_id: int
    name: str
    platform: str
    playtime: int  # in minutes
    icon_url: str | None = None

    # total_achivements: int | None = None


# unlocked_achivements: int | None = None
