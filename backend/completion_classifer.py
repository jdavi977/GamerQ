from enum import Enum

class CompletionStatus(str, Enum):
    COMPLETE = 'Complete'
    LIKELY_COMPELTE = 'Likely Complete'
    INCOMPLETE = 'Incomplete'
    MANUAL_REVIEW = 'Manual Review'

def classify_game_completion(
        earned_achievements: int,
        total_achievements: int,
        min_achievements: int = 5,
        likely_complete_threshold: float = 80.0
) -> CompletionStatus:
    
    if total_achievements <= 0:
        return CompletionStatus.MANUAL_REVIEW

    if total_achievements < min_achievements:
        return CompletionStatus.MANUAL_REVIEW

    percent = (earned_achievements / total_achievements) * 100

    if percent == 100:
        return CompletionStatus.COMPLETE

    if percent <= likely_complete_threshold:
        return CompletionStatus.LIKELY_COMPELTE

    if percent >= likely_complete_threshold and percent < 100:
        return CompletionStatus.LIKELY_COMPELTE

    return CompletionStatus.INCOMPLETE

    