import json
from datetime import datetime, timedelta, timezone

import pytest

from backend.game_data import Achievement, Game
from backend.json_storage import (
    ACHIEVEMENTS_FILE,
    LIBRARY_FILE,
    create_timestamp,
    load_game_achievements,
    load_library,
    save_game_achievements,
    save_games,
)


GAME = Game(app_id=550, name="Left 4 Dead 2", platform="steam", playtime=120)
ACHIEVEMENT = Achievement(api_name="ACH_WIN", achieved=1, unlock_time=1700000)


# The storage paths are relative, so saves land in tmp_path instead of data/
@pytest.fixture
def data_folder(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    return tmp_path / "data"


def load_json(path):
    with open(path, encoding="utf-8") as file:
        return json.load(file)


# ----- create_timestamp -----


def test_timestamp_has_only_one_key():
    result = create_timestamp()

    assert len(result) == 1


def test_timestamp_is_utc():
    result = create_timestamp()
    time = datetime.fromisoformat(result["fetched_at"])

    assert time.utcoffset() == timedelta(0)


def test_timestamp_is_the_current_time():
    before = datetime.now(timezone.utc)
    result = create_timestamp()
    after = datetime.now(timezone.utc)

    time = datetime.fromisoformat(result["fetched_at"])

    assert before <= time <= after


# ----- overwriting -----


def test_library_save_overwrites_existing_file(data_folder):
    new_game = GAME.model_copy(update={"name": "Portal 2"})

    save_games([GAME])
    save_games([new_game])

    assert load_json(LIBRARY_FILE)["games"] == [new_game.model_dump()]
    assert [file.name for file in data_folder.iterdir()] == ["library.json"]


def test_achievement_save_overwrites_existing_entry(data_folder):
    new_achievement = ACHIEVEMENT.model_copy(update={"api_name": "ACH_NEW"})

    save_game_achievements(550, [ACHIEVEMENT])
    save_game_achievements(550, [new_achievement])

    saved = load_json(ACHIEVEMENTS_FILE)["550"]["achievements"]

    assert saved == [new_achievement.model_dump()]
    assert [file.name for file in data_folder.iterdir()] == [
        "achievements.json"
    ]


# ----- fetched_at in achievement files -----


def test_achievement_file_has_fetched_at(data_folder):
    before = datetime.now(timezone.utc)
    save_game_achievements(550, [ACHIEVEMENT])
    after = datetime.now(timezone.utc)

    saved = load_json(ACHIEVEMENTS_FILE)["550"]
    time = datetime.fromisoformat(saved["fetched_at"])

    assert before <= time <= after


# ----- loading saved data -----


def test_saved_library_loads_back_into_games(data_folder):
    save_games([GAME])

    assert load_library() == [GAME]


def test_load_library_returns_empty_list_when_no_file(data_folder):
    assert load_library() == []


def test_saved_achievements_load_back_into_achievements(data_folder):
    save_game_achievements(550, [ACHIEVEMENT])

    assert load_game_achievements(550) == [ACHIEVEMENT]


def test_load_game_achievements_returns_empty_list_for_unknown_game(
    data_folder,
):
    save_game_achievements(550, [ACHIEVEMENT])

    assert load_game_achievements(10) == []
