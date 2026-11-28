import random
from collections import Counter
from backend.completion_classifier import process_game_completion
from backend.json_storage import load_game_achievements, load_library


def normalized_genres(game):
    # return non-case-sensitive genre names
    return {
        genre.strip().casefold()
        for genre in (game.genres or [])
        if isinstance(genre, str) and genre.strip()
    }


def recommend_games(limit=5, eligible_ids=None):
    completed_genres = []
    incomplete_genres = []

    for game in load_library():
        genres = normalized_genres(game)

        if not genres:
            continue

        achievements = load_game_achievements(game.app_id) or []
        result = process_game_completion(game.app_id, achievements)

        status = " ".join(
            str(result.get("completion_status", "")).replace("_", " ").split()
        ).casefold()

        if status in {"complete", "likely complete"}:
            completed_genres.append(genres)
        elif status == "incomplete":
            if eligible_ids is None or game.app_id in eligible_ids:
                incomplete_genres.append((game, genres))

    if not completed_genres:
        return []

    # frequency counter
    genre_counter = Counter(
        genre for genres in completed_genres for genre in genres
    )

    completed_count = len(completed_genres)

    recommendations = []

    for game, genres in incomplete_genres:
        score = (
            100
            * sum(
                genre_counter.get(genre, 0) / completed_count
                for genre in genres
            )
            / len(genres)
        )

        if score == 0:
            continue

        recommendations.append(
            {
                "game": game,
                "score": score,
                "matched_genres": [
                    genre
                    for genre in game.genres
                    if isinstance(genre, str)
                    and genre.strip().casefold() in genre_counter
                ],
            }
        )

    recommendations.sort(
        key=lambda r: (-r["score"], r["game"].name.casefold())
    )

    for item in recommendations:
        item["score"] = round(item["score"], 1)

    top_recommendations = recommendations[:20]

    selected = random.sample(
        top_recommendations, min(limit, len(top_recommendations))
    )

    selected.sort(key=lambda r: r["score"], reverse=True)

    return selected


# this is for tesitng purposes
if __name__ == "__main__":
    recommendations = recommend_games()

    if not recommendations:
        print("No recommendations available.")

    for index, item in enumerate(recommendations, start=1):
        game = item["game"]

        print(f"\nRecommendation #{index}")
        print(f"Game: {game.name}")
        print(f"App ID: {game.app_id}")
        print(f"Genres: {game.genres}")
        print(f"Matched Genres: {item['matched_genres']}")
        print(f"Similarity Score: {item['score']}%")
