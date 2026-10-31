from backend.completion_classifer import (
    classify_game_completion,
    CompletionStatus
)

def test_game_complete():
    """
    Tests classify_game_completion() for a game that is complete (earned_achievements == total_achievements).

    Arguments: 
        earned_achievements (int): The number of achievements earned.
        total_achievements (int): The total number of achievements in the game.

    Returns:
        CompletionStatus: The completion status of the game.

    """
    assert classify_game_completion(10, 10) == CompletionStatus.COMPLETE


def test_game_likely_complete():
    """
    Tests classify_game_completion() for a game that is likely complete (earned_achievements < total_achievements).

    Arguments:
        earned_achievements (int): The number of achievements earned.
        total_achievements (int): The total number of achievements in the game.

    Returns:
        CompletionStatus: The completion status of the game.
    """
    assert classify_game_completion(8, 10) == CompletionStatus.LIKELY_COMPLETE


def test_game_incomplete():
    """
    Tests classify_game_completion() for a game that is incomplete (earned_achievements < total_achievements).

    Arguments:
        earned_achievements (int): The number of achievements earned.
        total_achievements (int): The total number of achievements in the game.

    Returns:
        CompletionStatus: The completion status of the game.
    """
    assert classify_game_completion(2, 10) == CompletionStatus.INCOMPLETE

# We should eventually add more tests for edge cases, such as when earned_achievements is greater than total_achievements, or when total_achievements is <= 0.

