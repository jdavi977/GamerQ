import json
from enum import Enum
from pathlib import Path

MANUAL_STATUS_FILE = Path("data/manual_status.json")
COMPLETION_STATUS_FILE = Path("data/completion_status.json")


class CompletionStatus(str, Enum):
    COMPLETE = "Complete"
    LIKELY_COMPLETE = "Likely Complete"
    INCOMPLETE = "Incomplete"
    MANUAL_REVIEW = "Manual Review"


def classify_game_completion(
    earned_achievements: int,
    total_achievements: int,
    min_achievements: int = 5,
    likely_complete_threshold: float = 80.0,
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

    locked_achievements = total_achievements - earned_achievements

    if total_achievements == 0:
        percentage = 0.0

    else:
        percentage = (earned_achievements / total_achievements) * 100

    return {
        "total_achievements": total_achievements,
        "earned_achievements": earned_achievements,
        "locked_achievements": locked_achievements,
        "percentage": round(percentage, 2),
    }


def process_game_completion(game_id: int, achievements):
    progress = calc_achievement_progress(achievements)

    status = classify_game_completion(
        earned_achievements=progress["earned_achievements"],
        total_achievements=progress["total_achievements"],
    )

    results = {
        "app_id": game_id,
        "total_achievements": progress["total_achievements"],
        "earned_achievements": progress["earned_achievements"],
        "locked_achievements": progress["locked_achievements"],
        "achievement_percentage": progress["percentage"],
        "completion_status": status.value,
    }

    return results


def save_completion_result(result: dict):
    COMPLETION_STATUS_FILE.parent.mkdir(parents=True, exist_ok=True)

    if COMPLETION_STATUS_FILE.exists():
        with open(COMPLETION_STATUS_FILE, "r", encoding="utf-8") as file:
            try:
                saved_results = json.load(file)
            except json.JSONDecodeError:
                saved_results = {}
    else:
        saved_results = {}

    app_id = str(result["app_id"])
    saved_results[app_id] = result

    with open(COMPLETION_STATUS_FILE, "w", encoding="utf-8") as file:
        json.dump(saved_results, file, indent=4)


def load_manual_status():
    """
    Returns the saved manual status file,
    or an empty dict if there is none
    """
    if not MANUAL_STATUS_FILE.exists():
        return {}
    with open(MANUAL_STATUS_FILE, "r", encoding="utf-8") as file:
        try:
            return json.load(file)
        except json.JSONDecodeError:
            return {}


def load_completion_status():
    """
    Returns the completion status file,
    or an empty dict if there is none
    """
    if not COMPLETION_STATUS_FILE.exists():
        return {}
    with open(COMPLETION_STATUS_FILE, "r", encoding="utf-8") as file:
        try:
            return json.load(file)
        except json.JSONDecodeError:
            return {}


def save_manual_status(data):
    """Writes the manual status dict to the file"""
    MANUAL_STATUS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(MANUAL_STATUS_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


def set_manual_status(app_id, status: str):
    """
    Saves a manual completion status for a game to manual_status.json.
    Overwrites any manual status the game already has.

    Args:
        app_id: The Steam app ID of the game
        status: The completion status to save. Must be one of the
            CompletionStatus values ("Complete", "Likely Complete",
            "Incomplete", "Manual Review")

    Raises:
        ValueError: If status is not a valid CompletionStatus value
    """
    valid_status = [s.value for s in CompletionStatus]
    if status not in valid_status:
        raise ValueError(f"Invalid status: {status}")

    data = load_manual_status()
    data[str(app_id)] = {"manual_completion_status": status}
    save_manual_status(data)


def clear_manual_status(app_id):
    """
    Removes a game's manual status from manual_status.json, so its
    status goes back to the automatic one. Does nothing if the game
    has no manual status.

    Args:
        app_id: The Steam app ID of the game
    """
    data = load_manual_status()
    if str(app_id) in data:
        del data[str(app_id)]
        save_manual_status(data)


def get_status(app_id):
    """
    Returns the completion status of a game. A manual status from
    manual_status.json takes priority over the automatic status
    from completion_status.json.

    Args:
        app_id: The Steam app ID of the game

    Returns:
        A dict with two keys:
            "completion_status": the status string, or None if the
                game is in neither file
            "is_manual": True if the status came from manual_status.json,
                otherwise False
    """
    data = load_manual_status()
    if str(app_id) in data:
        return {
            "completion_status": data[str(app_id)]["manual_completion_status"],
            "is_manual": True,
        }
    else:
        data = load_completion_status()
        if str(app_id) in data:
            return {
                "completion_status": data[str(app_id)]["completion_status"],
                "is_manual": False,
            }
        else:
            return {"completion_status": None, "is_manual": False}
