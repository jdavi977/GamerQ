from backend.completion_classifier import (
    classify_game_completion,
    CompletionStatus,
)


def test_all_earned_returns_complete():
    """
    Returns COMPLETE when every achievement is earned

    Given: 10 of 10 achievements earned
    Expect: CompletionStatus.COMPLETE
    """
    assert classify_game_completion(10, 10) == CompletionStatus.COMPLETE


def test_at_least_80_percent_returns_likely_complete():
    """
    Returns LIKELY_COMPLETE when at least 80% of achievements are earned

    Given: 8 of 10 achievements earned
    Expect: CompletionStatus.LIKELY_COMPLETE
    """
    assert classify_game_completion(8, 10) == CompletionStatus.LIKELY_COMPLETE


def test_under_80_percent_returns_incomplete():
    """
    Returns INCOMPLETE when less than 80% of achievements are earned

    Given: 2 of 10 achievements earned
    Expect: CompletionStatus.INCOMPLETE
    """
    assert classify_game_completion(2, 10) == CompletionStatus.INCOMPLETE


# We should eventually add more tests for edge cases,
# such as when earned_achievements is greater than total_achievements,
#  or when total_achievements is <= 0.
