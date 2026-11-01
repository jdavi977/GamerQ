from datetime import datetime, timedelta, timezone
from pathlib import Path

from backend.json_storage import achievements_file, create_timestamp


# ----- create_timestamp -----

def test_timestamp_has_fetched_at():
    result = create_timestamp()

    assert "fetched_at" in result


def test_timestamp_has_only_one_key():
    result = create_timestamp()

    assert len(result) == 1


def test_timestamp_is_text():
    result = create_timestamp()

    assert isinstance(result["fetched_at"], str)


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


# ----- achievements_file -----

def test_file_path():
    path = achievements_file(550)

    assert path == Path("data") / "achievements" / "550.json"


def test_file_name_uses_game_id():
    assert achievements_file(730).name == "730.json"


def test_file_is_in_achievements_folder():
    path = achievements_file(550)

    assert path.parent == Path("data") / "achievements"


def test_file_is_a_path():
    assert isinstance(achievements_file(550), Path)