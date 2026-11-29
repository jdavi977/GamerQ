def completion_percentage(completion_data, game):
    """
    Returns a game's achievement percentage from the completion data.

    Args:
        completion_data: The dict returned by load_completion_status()
        game: The Game object to look up

    Returns:
        The percentage as a float, or None if the game has no
        achievements or is not in the completion data. A game with
        achievements but none earned returns 0.0.
    """
    game_data = completion_data.get(str(game.app_id))
    if game_data is None or game_data["total_achievements"] == 0:
        return None
    else:
        return game_data["achievement_percentage"]


def sort_games(games, sort_by, descending=False, completion_data=None):
    """
    Returns a new sorted list of games. The original list is not changed.

    Games with no playtime go last when sorting by playtime, and games
    with no completion percentage go last when sorting by completion
    percent, in both ascending and descending order.

    Args:
        games: A list of Game objects
        sort_by: "Title", "Playtime" or "Completion Percent"
        descending: True to sort from highest to lowest (or Z to A)
        completion_data: The dict returned by load_completion_status().
            Required when sorting by "Completion Percent".

    Returns:
        A new list of Game objects in sorted order

    Raises:
        ValueError: If sort_by is not one of the options above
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
    elif sort_by == "Completion Percent":
        has_value = []
        missing_value = []
        for game in games:
            if (completion_percentage(completion_data, game)) is not None:
                has_value.append(game)
            else:
                missing_value.append(game)
        return (
            sorted(
                has_value,
                key=lambda game: completion_percentage(completion_data, game),
                reverse=descending,
            )
            + missing_value
        )
    else:
        raise ValueError("Incorrect sorting value")
