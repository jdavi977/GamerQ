from backend.completion_classifer import (
    classify_game_completion,
    CompletionStatus
)

def test_game_complete():
    assert classify_game_completion(10, 10) == CompletionStatus.COMPLETE

def test_game_likely_complete():
    assert classify_game_completion(8, 10) == CompletionStatus.LIKELY_COMPELTE

def test_game_incomplete():
    assert classify_game_completion(2, 10) == CompletionStatus.INCOMPLETE

# We should eventually add more tests for edge cases, such as when earned_achievements is greater than total_achievements, or when total_achievements is <= 0.

