import json
from enum import Enum
from pathlib import Path

class CompletionStatus(str, Enum):
    COMPLETE = 'Complete'
    LIKELY_COMPLETE = 'Likely Complete'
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

    percent = (earned_achievements / total_achievements) * 100

    if percent == 100:
        return CompletionStatus.COMPLETE

    if total_achievements < min_achievements:
        return CompletionStatus.MANUAL_REVIEW

    if percent >= likely_complete_threshold:
        return CompletionStatus.LIKELY_COMPLETE

    return CompletionStatus.INCOMPLETE

def calc_achievement_progress(achievements):

    total_achievements = len(achievements)

    earned_achievements = 0

    for achievement in achievements:
        if achievement.achieved:
            earned_achievements += 1

    locked_achievements = (total_achievements - earned_achievements
    )

    if total_achievements == 0:
        percentage = 0.0

    else:
        percentage = (earned_achievements / total_achievements) * 100

    return {
        "total_achievements": total_achievements,
        "earned_achievements": earned_achievements,
        "locked_achievements": locked_achievements,
        "percentage": round(percentage, 2)
    }

def process_game_completion(
        game_id: int,
        achievements
        
):
    progress = calc_achievement_progress(achievements)

    status = classify_game_completion(
        earned_achievements = progress['earned_achievements'],
        total_achievements = progress['total_achievements']
        
        )

    results = {
        "app_id": game_id,
        "total_achievements":
            progress["total_achievements"],
        "earned_achievements":
            progress["earned_achievements"],
        "locked_achievements":
            progress["locked_achievements"],
        "achievement_percentage":
            progress["percentage"],
        "completion_status":
            status.value

    }

    return results

def save_completion_result(
        result: dict,
        output_field: str = 'data/completion_status.json'
):
    output_path = Path(output_field)

    output_path.parent.mkdir(
        parents = True,
        exist_ok = True
    )

    if output_path.exists():
        with open(
            output_path, 'r', encoding = 'utf-8'
        ) as file:
            try:
                saved_results = json.load(file)
            except json.JSONDecodeError:
                saved_results = {}
    else:
        saved_results = {}

    app_id = str(result['app_id'])
    saved_results[app_id] = result

    with open(
        output_path, 'w', encoding = 'utf-8'
    ) as file:
        json.dump(
            saved_results,
            file,
            indent = 4
        )

  


    