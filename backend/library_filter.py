from backend import json_storage


def sort_games(games, sort_by, descending=False):
    """
    Sorting for title and playtime
    """
    if sort_by == "Title":
        return sorted(
            games, key=lambda game: game.name.casefold(), reverse=descending
        )
    elif sort_by == "Playtime":
        has_value = [game for game in games if game.playtime != 0]
        missing = [game for game in games if game.playtime == 0]

        return (
            sorted(
                has_value, key=lambda game: game.playtime, reverse=descending
            )
            + missing
        )
    else:
        raise ValueError("Incorrect sorting value")


games = json_storage.load_library()
for descending in (True, False):
    result = sort_games(games, "Playtime", descending)
    print(
        len(result),
        [g.playtime for g in result[:3]],
        [g.playtime for g in result[-3:]],
    )
