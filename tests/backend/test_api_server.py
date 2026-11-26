from backend.game_data import Game
from backend.steam_errors import SteamError, SteamErrorCode
from backend import api_server

GAME_OBJECTS = [
    Game(app_id=550, name="Left 4 Dead 2", platform="steam", playtime=120),
    Game(app_id=10, name="Counter-Strike", platform="steam", playtime=344),
    Game(app_id=620, name="Portal 2", platform="steam", playtime=985),
]

STEAM_ID = "76561198000000000"


def fake_import_lib(steam_id):
    """
    Fake function for import_lib that returns a list of Game Objects
    """
    return GAME_OBJECTS


def fake_needs_refresh(app_id):
    """
    Fake achievement_data_needs_refresh that always returns True, so tests
    don't depend on the real data/achievements.json
    """
    return True


def test_no_errors_return_library_with_no_warning(monkeypatch):
    """
    Returns expected dictionary when running get_steam_library

    Given: No errors when running get_steam_library
    Expect: successful library and game achievement import
    """

    def fake_import_game_achievements(steam_id, game_id):
        """
        Fake import_game_achievements that returns an empty list
        """
        return []

    expected = {
        "warning": None,
        "steam_id": STEAM_ID,
        "game_count": 3,
        "games": GAME_OBJECTS,
    }
    monkeypatch.setattr(api_server, "import_lib", fake_import_lib)
    monkeypatch.setattr(
        api_server, "achievement_data_needs_refresh", fake_needs_refresh
    )
    monkeypatch.setattr(
        api_server, "import_game_achievements", fake_import_game_achievements
    )
    assert api_server.get_steam_library(STEAM_ID) == expected


def test_403_stops_after_first_game(monkeypatch):
    """
    Checks if get_steam_library loop for importing achievements
    stops after the first game when given a SteamError

    Given: ACHIEVEMENTS_UNAVAILABLE during import_game_achievements
    Expect: calls variable to only have one game_id recorded
    """
    calls = []

    def fake_import_game_achievements(steam_id, game_id):
        """
        Fake function for import_game_achievements that records game_id
        and raises ACHIEVEMENTS_UNAVAILABLE steam error
        """
        calls.append(game_id)
        raise SteamError(SteamErrorCode.ACHIEVEMENTS_UNAVAILABLE, steam_id)

    monkeypatch.setattr(api_server, "import_lib", fake_import_lib)
    monkeypatch.setattr(
        api_server, "achievement_data_needs_refresh", fake_needs_refresh
    )
    monkeypatch.setattr(
        api_server, "import_game_achievements", fake_import_game_achievements
    )
    api_server.get_steam_library(STEAM_ID)
    assert calls == [GAME_OBJECTS[0].app_id]


def test_other_errors_keep_going(monkeypatch):
    """
    Checks if get_steam_library loop for importing achievements
    continue even when given a REQUEST_FAILED steam error

    Given: REQUEST_FAILED during import_game_achievements
    Expect: function to continue with the loop, returning expected variable
    """
    calls = []
    expected = {
        "warning": None,
        "steam_id": STEAM_ID,
        "game_count": 3,
        "games": GAME_OBJECTS,
    }

    def fake_import_game_achievements(steam_id, game_id):
        """
        Fake function for import_game_achievements that records game_id
        and raises REQUEST_FAILED steam error
        """
        calls.append(game_id)
        raise SteamError(SteamErrorCode.REQUEST_FAILED, steam_id)

    monkeypatch.setattr(api_server, "import_lib", fake_import_lib)
    monkeypatch.setattr(
        api_server, "achievement_data_needs_refresh", fake_needs_refresh
    )
    monkeypatch.setattr(
        api_server, "import_game_achievements", fake_import_game_achievements
    )
    assert api_server.get_steam_library(STEAM_ID) == expected


# ----- skipping achievement imports for recent data -----


def test_recent_data_skips_achievement_import(monkeypatch):
    """
    Skips the achievement import when the data is less than 24 hours

    Given: Given a False for achievement_data_needs_refresh
    Expect: achievement import to be skipped, leaving an empty list
    """

    calls = []

    def fake_achievement_data_needs_refresh(game_id):
        """
        Fake function that returns False for data refreshing
        """
        return False

    def fake_import_game_achievements(steam_id, game_id):
        """
        Fake function that appends game_id to calls list
        """
        calls.append(game_id)
        return []

    monkeypatch.setattr(api_server, "import_lib", fake_import_lib)
    monkeypatch.setattr(
        api_server,
        "achievement_data_needs_refresh",
        fake_achievement_data_needs_refresh,
    )
    monkeypatch.setattr(
        api_server, "import_game_achievements", fake_import_game_achievements
    )
    api_server.get_steam_library(STEAM_ID)
    assert calls == []


def test_outdated_data_imports_achievements(monkeypatch):
    """
    Tests if the achievement import goes through when the data is over 24 hours

    Given: Given a True for achievement_data_needs_refresh
    Expect: achievement import to go through, leaving a list of game ids
    """

    calls = []

    def fake_achievement_data_needs_refresh(game_id):
        """
        Fake function that returns True for data refreshing
        """
        return True

    def fake_import_game_achievements(steam_id, game_id):
        """
        Fake function that appends game_id to calls list
        """
        calls.append(game_id)
        return []

    monkeypatch.setattr(api_server, "import_lib", fake_import_lib)
    monkeypatch.setattr(
        api_server,
        "achievement_data_needs_refresh",
        fake_achievement_data_needs_refresh,
    )
    monkeypatch.setattr(
        api_server, "import_game_achievements", fake_import_game_achievements
    )
    api_server.get_steam_library(STEAM_ID)
    assert calls == [550, 10, 620]
