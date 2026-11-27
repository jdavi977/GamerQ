import pytest

from backend import completion_classifier


@pytest.fixture
def data_folder(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    return tmp_path / "data"


def test_all_earned_returns_complete():
    """
    Returns COMPLETE when every achievement is earned

    Given: 10 of 10 achievements earned
    Expect: CompletionStatus.COMPLETE
    """
    assert (
        completion_classifier.classify_game_completion(10, 10)
        == completion_classifier.CompletionStatus.COMPLETE
    )


def test_at_least_80_percent_returns_likely_complete():
    """
    Returns LIKELY_COMPLETE when at least 80% of achievements are earned

    Given: 8 of 10 achievements earned
    Expect: CompletionStatus.LIKELY_COMPLETE
    """
    assert (
        completion_classifier.classify_game_completion(8, 10)
        == completion_classifier.CompletionStatus.LIKELY_COMPLETE
    )


def test_under_80_percent_returns_incomplete():
    """
    Returns INCOMPLETE when less than 80% of achievements are earned

    Given: 2 of 10 achievements earned
    Expect: CompletionStatus.INCOMPLETE
    """
    assert (
        completion_classifier.classify_game_completion(2, 10)
        == completion_classifier.CompletionStatus.INCOMPLETE
    )


# We should eventually add more tests for edge cases,
# such as when earned_achievements is greater than total_achievements,
#  or when total_achievements is <= 0.


def test_saves_status_success(data_folder):
    """
    Saves a valid manual status to manual_status.json

    Given: Game 550 set to "Complete"
    Expect: The manual status file contains only game 550 with "Complete"
    """
    completion_classifier.set_manual_status(550, "Complete")
    assert completion_classifier.load_manual_status() == {
        "550": {"manual_completion_status": "Complete"}
    }


def test_overriding_manual_status_success(data_folder):
    """
    Overwrites a game's manual status when it is set again

    Given: Game 550 set to "Incomplete", then set to "Complete"
    Expect: The manual status file contains game 550 with "Complete"
    """
    completion_classifier.set_manual_status(550, "Incomplete")
    completion_classifier.set_manual_status(550, "Complete")
    assert completion_classifier.load_manual_status() == {
        "550": {"manual_completion_status": "Complete"}
    }


def test_set_manual_status_keeps_previous_games(data_folder):
    """
    Keeps other games' manual statuses when a new game is set

    Given: Game 550 set to "Manual Review", then game 620 set to "Complete"
    Expect: The manual status file contains both games with their statuses
    """
    completion_classifier.set_manual_status(550, "Manual Review")
    completion_classifier.set_manual_status(620, "Complete")
    assert completion_classifier.load_manual_status() == {
        "550": {"manual_completion_status": "Manual Review"},
        "620": {"manual_completion_status": "Complete"},
    }


def test_invalid_set_status_returns_value_error(data_folder):
    """
    Raises ValueError and saves nothing when the status is not valid

    Given: Game 550 set to "Done", which is not a CompletionStatus value
    Expect: ValueError is raised and the manual status file stays empty
    """
    with pytest.raises(ValueError) as error:
        completion_classifier.set_manual_status(550, "Done")
    assert str(error.value) == "Invalid status: Done"
    assert completion_classifier.load_manual_status() == {}


def test_clear_manual_status_success(data_folder):
    """
    Removes a game's manual status from manual_status.json

    Given: Game 550 set to "Incomplete", then cleared
    Expect: The manual status file is empty
    """
    completion_classifier.set_manual_status(550, "Incomplete")
    completion_classifier.clear_manual_status(550)
    assert completion_classifier.load_manual_status() == {}


def test_clear_manual_status_keeps_other_games(data_folder):
    """
    Only removes the cleared game and keeps other games' manual statuses

    Given: Game 550 set to "Incomplete", game 620 set to "Complete",
        then game 620 cleared
    Expect: The manual status file contains only game 550 with "Incomplete"
    """
    completion_classifier.set_manual_status(550, "Incomplete")
    completion_classifier.set_manual_status(620, "Complete")
    completion_classifier.clear_manual_status(620)
    assert completion_classifier.load_manual_status() == {
        "550": {"manual_completion_status": "Incomplete"}
    }


def test_clear_manual_status_does_not_crash(data_folder):
    """
    Does nothing when clearing a game that has no manual status

    Given: No manual status file exists, then game 550 cleared
    Expect: No error is raised
    """
    completion_classifier.clear_manual_status(550)


def test_clear_manual_status_game_not_in_file(data_folder):
    """
    Does nothing when clearing a game that has no manual status

    Given: Game 620 set to "Complete", then game 550 cleared
    Expect: No error is raised and game 620 is unchanged
    """
    completion_classifier.set_manual_status(620, "Complete")
    completion_classifier.clear_manual_status(550)
    assert completion_classifier.load_manual_status() == {
        "620": {"manual_completion_status": "Complete"}
    }


def test_manual_status_superseeds_completion_file(data_folder):
    """
    Returns the manual status over the automatic status when both exist

    Given: Game 550 set to "Complete" in the manual status file and
        "Incomplete" in the completion status file
    Expect: get_status returns "Complete" with is_manual True
    """
    completion_classifier.set_manual_status(550, "Complete")
    completion_classifier.save_completion_result(
        {"app_id": 550, "completion_status": "Incomplete"}
    )
    assert completion_classifier.get_status(550) == {
        "completion_status": "Complete",
        "is_manual": True,
    }


def test_get_status_automatic_fall_back(data_folder):
    """
    Returns the automatic status when the game has no manual status

    Given: Game 550 saved as "Incomplete" in the completion status file only
    Expect: get_status returns "Incomplete" with is_manual False
    """
    completion_classifier.save_completion_result(
        {"app_id": 550, "completion_status": "Incomplete"}
    )
    assert completion_classifier.get_status(550) == {
        "completion_status": "Incomplete",
        "is_manual": False,
    }


def test_game_not_found_get_status(data_folder):
    """
    Returns a None status when the game is in neither file

    Given: No manual status or completion status saved for game 550
    Expect: get_status returns None with is_manual False
    """
    assert completion_classifier.get_status(550) == {
        "completion_status": None,
        "is_manual": False,
    }


def test_back_to_automatic_after_clearing(data_folder):
    """
    Returns the automatic status again after the manual status is cleared

    Given: Game 550 saved as "Incomplete" in the completion status file,
        set to "Complete" manually, then cleared
    Expect: get_status returns "Incomplete" with is_manual False
    """
    completion_classifier.save_completion_result(
        {"app_id": 550, "completion_status": "Incomplete"}
    )
    completion_classifier.set_manual_status(550, "Complete")
    completion_classifier.clear_manual_status(550)
    assert completion_classifier.get_status(550) == {
        "completion_status": "Incomplete",
        "is_manual": False,
    }


def test_missing_file_load_manual_status(data_folder):
    """
    Returns an empty dict when the manual status file does not exist

    Given: No manual status file
    Expect: load_manual_status returns {}
    """
    assert completion_classifier.load_manual_status() == {}


def test_corrupted_json_file_load_manual_status(data_folder):
    """
    Returns an empty dict when the manual status file is not valid JSON

    Given: A manual status file containing "not_json"
    Expect: load_manual_status returns {}
    """
    data_folder.mkdir()
    (data_folder / "manual_status.json").write_text("not_json")
    assert completion_classifier.load_manual_status() == {}
