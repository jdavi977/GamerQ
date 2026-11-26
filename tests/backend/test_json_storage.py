import json
from datetime import datetime, timedelta, timezone

import pytest

from backend.game_data import Achievement, Game
from backend import json_storage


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


def write_achievements(data):
    json_storage.ACHIEVEMENTS_FILE.parent.mkdir()
    with open(json_storage.ACHIEVEMENTS_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file)


# ----- create_timestamp -----


def test_timestamp_returns_only_fetched_at():
    result = json_storage.create_timestamp()

    assert len(result) == 1


def test_timestamp_returns_utc_time():
    result = json_storage.create_timestamp()
    time = datetime.fromisoformat(result["fetched_at"])

    assert time.utcoffset() == timedelta(0)


def test_timestamp_returns_current_time():
    before = datetime.now(timezone.utc)
    result = json_storage.create_timestamp()
    after = datetime.now(timezone.utc)

    time = datetime.fromisoformat(result["fetched_at"])

    assert before <= time <= after


# ----- overwriting -----


def test_second_library_save_overwrites_file(data_folder):
    new_game = GAME.model_copy(update={"name": "Portal 2"})

    json_storage.save_games([GAME])
    json_storage.save_games([new_game])

    saved = load_json(json_storage.LIBRARY_FILE)["games"]

    assert saved == [new_game.model_dump()]
    assert [file.name for file in data_folder.iterdir()] == ["library.json"]


def test_second_achievement_save_overwrites_entry(data_folder):
    new_achievement = ACHIEVEMENT.model_copy(update={"api_name": "ACH_NEW"})

    json_storage.save_game_achievements(550, [ACHIEVEMENT])
    json_storage.save_game_achievements(550, [new_achievement])

    saved = load_json(json_storage.ACHIEVEMENTS_FILE)["550"]["achievements"]

    assert saved == [new_achievement.model_dump()]
    assert [file.name for file in data_folder.iterdir()] == [
        "achievements.json"
    ]


# ----- fetched_at in achievement files -----


def test_achievement_save_records_current_time(data_folder):
    before = datetime.now(timezone.utc)
    json_storage.save_game_achievements(550, [ACHIEVEMENT])
    after = datetime.now(timezone.utc)

    saved = load_json(json_storage.ACHIEVEMENTS_FILE)["550"]
    time = datetime.fromisoformat(saved["fetched_at"])

    assert before <= time <= after


# ----- loading saved data -----


def test_saved_library_returns_same_games(data_folder):
    json_storage.save_games([GAME])

    assert json_storage.load_library() == [GAME]


def test_missing_library_file_returns_empty_list(data_folder):
    assert json_storage.load_library() == []


def test_saved_achievements_return_same_achievements(data_folder):
    json_storage.save_game_achievements(550, [ACHIEVEMENT])

    assert json_storage.load_game_achievements(550) == [ACHIEVEMENT]


def test_unknown_game_returns_empty_list(data_folder):
    json_storage.save_game_achievements(550, [ACHIEVEMENT])

    assert json_storage.load_game_achievements(10) == []


# ----- load_achievement_fetched_date -----


def test_saved_achievements_return_fetched_at(data_folder):
    """
    Returns a string fetched_at date for a specific game

    Given: An achievement file that has an entry for a game with a fetched_date
    Expect: the fetched_at string value for that game
    """

    fetched_at = "2026-01-01T00:00:00+00:00"
    data = {"550": {"fetched_at": fetched_at, "achievements": []}}

    write_achievements(data)

    result = json_storage.load_achievement_fetched_date(550)
    assert result == fetched_at


def test_missing_game_returns_none(data_folder):
    """
    Returns None if the game is missing from the achievements file

    Given: An achievement file that does not have an entry for a game
    Expect: None
    """

    fetched_at = "2026-01-01T00:00:00+00:00"
    data = {"550": {"fetched_at": fetched_at, "achievements": []}}

    write_achievements(data)
    result = json_storage.load_achievement_fetched_date(10)
    assert result is None


def test_missing_achievements_file_returns_none(data_folder):
    """
    Returns None when no achievements file exists

    Given: No achievements file
    Expect: None
    """
    data_folder.mkdir()
    result = json_storage.load_achievement_fetched_date(10)
    assert result is None


# ----- achievement_data_needs_refresh -----


def test_missing_achievement_data_returns_true(data_folder):
    """
    Returns True when game achievement data is missing from achievement file

    Given: Missing game achievement data from achievement file
    Expect: True
    """
    fetched_at = "2026-01-01T00:00:00+00:00"
    data = {"550": {"fetched_at": fetched_at, "achievements": []}}

    write_achievements(data)
    result = json_storage.achievement_data_needs_refresh(10)
    assert result


def test_data_over_24_hours_old_returns_true(data_folder):
    """
    Returns True when fetched_at for a game is over 24 hours old

    Given: game data with a fetched value of over 24 hours
    Expect: True
    """
    fetched_at = (datetime.now(timezone.utc) - timedelta(hours=25)).isoformat()
    data = {"550": {"fetched_at": fetched_at, "achievements": []}}

    write_achievements(data)
    result = json_storage.achievement_data_needs_refresh(550)
    assert result


def test_data_under_24_hours_old_returns_false(data_folder):
    """
    Returns False when fetched_at for a game is less than 24 hours old

    Given: game data with a fetched value of over 24 hours
    Expect: False
    """
    fetched_at = (datetime.now(timezone.utc) - timedelta(hours=20)).isoformat()
    data = {"550": {"fetched_at": fetched_at, "achievements": []}}

    write_achievements(data)
    result = json_storage.achievement_data_needs_refresh(550)
    assert result is False
