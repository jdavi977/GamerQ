from datetime import datetime, timedelta, timezone
from pathlib import Path

from backend.json_storage import ACHIEVEMENTS_FILE, create_timestamp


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


# ----- ACHIEVEMENTS_FILE -----


def test_file_path():
    assert ACHIEVEMENTS_FILE == Path("data") / "achievements.json"


def test_file_name():
    assert ACHIEVEMENTS_FILE.name == "achievements.json"


def test_file_is_in_data_folder():
    assert ACHIEVEMENTS_FILE.parent == Path("data")


def test_file_is_a_path():
    assert isinstance(ACHIEVEMENTS_FILE, Path)
