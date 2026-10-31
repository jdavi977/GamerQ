from backend.completion_classifer import (
    classify_game_completion,
    CompletionStatus
)

def test_game_complete():
    assert classify_game_completion(10, 10) == CompletionStatus.COMPLETE


