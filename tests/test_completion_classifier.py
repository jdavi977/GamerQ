from backend.completion_classifer import (
    classify_game_completion,
    CompletionStatus,
)


def test_game_complete():
    """
    Tests if classify_game_completion()
    returns COMPLETE when all achievements are earned.
    """
    assert classify_game_completion(10, 10) == CompletionStatus.COMPLETE


def test_game_likely_complete():
    """
    Tests if classify_game_completion()
    returns LIKELY_COMPLETE when most achievements are earned.
    """
    assert classify_game_completion(8, 10) == CompletionStatus.LIKELY_COMPLETE


def test_game_incomplete():
    """
    Tests if classify_game_completion()
    returns INCOMPLETE when less than 80% of achievements are earned.
    """
    assert classify_game_completion(2, 10) == CompletionStatus.INCOMPLETE


# We should eventually add more tests for edge cases,
# such as when earned_achievements is greater than total_achievements,
#  or when total_achievements is <= 0.
