# return response response.json() which is Steam's JSOn
# exactly as it is returned from the api request
# return empty list for game achievements when 400 code
# error response is 'requested app has no status'
# raise SteamErrorCode.INVALID_STEAM_ID message for 400
# code with any other error response
# raise SteamErrorCode.ACHIEVEMENTS_UNAVAILABLE message
# for 403 code
# raise SteamErrorCode.REQUEST_FAILED for any other code
# for the HTTPStatusError
# raise SteamErrorCode.REQUEST_FAILED for request error
# where api request failed before steam answered

# we are first testing retrieve_game_achievements
# this function calls httpx.get(...) which is a real request
# that is something that we should avoid in tests
# we can instead replace httpx.get with a fake that returns whatever we choose
# monkeypatch is the tool, this is built into pytest
import httpx
import pytest

from backend.steam_api import retrieve_game_achievements
from backend.steam_errors import SteamError, SteamErrorCode


STEAM_ID = "76561198000000000"
GAME_ID = "100"


def test_success_returns_steam_json(monkeypatch):
    """
    Returns the expected Steam response for retrieving game achievements
    when Steam responds with 200

    Given: Steam returns 200 with "expected" message
    Expect: Steam's JSON returned unchanged
    """
    expected = {
        "playerstats": {
            "achievements": [
                {
                    "apiname": "ACH_HONK_A_CLOWNS_NOSE",
                    "achieved": 0,
                    "unlocktime": 0,
                    "name": "CL0WND",
                    "description": "Honk the noses of 10 Clowns.",
                },
                {
                    "apiname": "ACH_INCENDIARY_CLOWN_POSSE",
                    "achieved": 1,
                    "unlocktime": 1455339157,
                    "name": "FRIED PIPER",
                    "description": (
                        "Using a Molotov, burn a Clown leading"
                        " at least 10 Common Infected. "
                    ),
                },
            ]
        }
    }

    def fake_get(url, params, timeout):
        request = httpx.Request("GET", url)
        return httpx.Response(200, json=expected, request=request)

    monkeypatch.setattr(httpx, "get", fake_get)
    assert retrieve_game_achievements(STEAM_ID, GAME_ID) == expected


def test_403_raises_achievements_unavailable(monkeypatch):
    """
    Raise ACHIEVEMENTS_UNAVAILABLE when Steam responds with 403

    Given: Steam returns 403 with "Profile is not public"
    Expect: SteamError with code ACHIEVEMENTS_UNAVAILABLE
    """
    message = {
        "playerstats": {"error": "Profile is not public", "success": False}
    }

    def fake_get(url, params, timeout):
        request = httpx.Request("GET", url)
        return httpx.Response(403, json=message, request=request)

    monkeypatch.setattr(httpx, "get", fake_get)
    with pytest.raises(SteamError) as error:
        retrieve_game_achievements(STEAM_ID, GAME_ID)

    assert error.value.code == SteamErrorCode.ACHIEVEMENTS_UNAVAILABLE


def test_400_no_stats_returns_empty_achievements(monkeypatch):
    """
    Return playerstats with empty achievements list when
    Steam responds with 400 and message is "Requested app has no stats"

    Given: Steam returns 400 with "Requested app has no stats"
    Expect: {"playerstats": {"achievements": []}}
    """
    expected = {"playerstats": {"achievements": []}}
    message = {
        "playerstats": {
            "error": "Requested app has no stats",
            "success": False,
        }
    }

    def fake_get(url, params, timeout):
        request = httpx.Request("GET", url)
        return httpx.Response(400, json=message, request=request)

    monkeypatch.setattr(httpx, "get", fake_get)
    assert retrieve_game_achievements(STEAM_ID, GAME_ID) == expected


def test_400_bad_steam_id_raises_invalid_steam_id(monkeypatch):
    """
    Raises INVALID_STEAM_ID when Steam responds with 400
    with any other text body other than "Requested app has no stats"

    Given: Steam returns 400 with any text body
    Expect: SteamError with code INVALID_STEAM_ID
    """

    def fake_get(url, params, timeout):
        request = httpx.Request("GET", url)
        return httpx.Response(
            400,
            text="Unknown problem determining WebApi request destination.",
            request=request,
        )

    monkeypatch.setattr(httpx, "get", fake_get)
    with pytest.raises(SteamError) as error:
        retrieve_game_achievements(STEAM_ID, GAME_ID)

    assert error.value.code == SteamErrorCode.INVALID_STEAM_ID


@pytest.mark.parametrize("status_code", [401, 429, 500, 503])
def test_other_http_errors_raise_request_failed(monkeypatch, status_code):
    """
    Raises REQUEST_FAILED when Steam responds with
    code 401, 429, 500, 503 with any text body

    Given: Steam returns code 401, 429, 500, 503 with any text body
    Expect: SteamError with code REQUEST_FAILED
    """

    def fake_get(url, params, timeout):
        request = httpx.Request("GET", url)
        return httpx.Response(
            status_code,
            text="message",
            request=request,
        )

    monkeypatch.setattr(httpx, "get", fake_get)
    with pytest.raises(SteamError) as error:
        retrieve_game_achievements(STEAM_ID, GAME_ID)

    assert error.value.code == SteamErrorCode.REQUEST_FAILED


def test_network_error_raises_request_failed(monkeypatch):
    """
    Raises REQUEST_FAILED when httpx.ConnectError occurs

    Given: the request fails before Steam answers (httpx.ConnectError raised)
    Expect: SteamError with code REQUEST_FAILED
    """

    def fake_get(url, params, timeout):
        raise httpx.ConnectError("connection error")

    monkeypatch.setattr(httpx, "get", fake_get)
    with pytest.raises(SteamError) as error:
        retrieve_game_achievements(STEAM_ID, GAME_ID)

    assert error.value.code == SteamErrorCode.REQUEST_FAILED
