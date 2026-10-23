# Steam Web API error behaviour
#
# VERIFIED (tested 2026-10-23 with a nonexistent Steam ID, 76561190000000000):
#   GetOwnedGames
#     -> HTTP 400, HTML body (not JSON): "Missing required routing parameter"
#   GetPlayerAchievements
#     -> HTTP 400, HTML body (not JSON):
#        "Unknown problem determining WebApi request destination."
#   Note: response.json() will raise on these, so check the status before parsing.
#
# VERIFIED (tested 2026-10-23 with a fully private account, 76561198247066976):
#   GetOwnedGames, private profile
#     -> HTTP 200, {"response": {}}
#   GetPlayerAchievements, private profile (same result for appid 440 and 730)
#     -> HTTP 403, {"playerstats": {"error": "Profile is not public", "success": false}}
#
# TESTED 2026-10-23 with public profile + private "Game details", 76561198280393512:
#   GetPlayerAchievements (appid 440 and 730)
#     -> HTTP 403, same "Profile is not public" body
#   GetOwnedGames
#     -> HTTP 200, FULL library returned (game_count 170), NOT {"response": {}}
#     Unconfirmed why: possibly because STEAM_API_KEY belongs to this account,
#     or the privacy change had not taken effect yet. Retest with an account
#     that does not own the API key before relying on this.

from enum import Enum

class SteamErrorCode(Enum):
    # name = (http_status, user-facing message)
    INVALID_STEAM_ID = (
        400,
        "Steam could not find that account. Check that the Steam ID is a valid "
        "17-digit ID starting with 7656.",
    )
    LIBRARY_UNAVAILABLE = (
        404,
        "No games found. The Steam profile may be private, or the account has no games.",
    )
    ACHIEVEMENTS_UNAVAILABLE = (
        403,
        "Could not load achievements. Make sure the Steam profile and 'Game details' "
        "are both set to Public in Steam > Edit Profile > Privacy Settings.",
    )
    REQUEST_FAILED = (502, "Could not reach Steam. Please try again later.")

    def __init__(self, status_code: int, message: str):
        self.status_code = status_code
        self.message = message


class SteamError(Exception):
    def __init__(self, code: SteamErrorCode, steam_id: str | None = None):
        super().__init__(code.message)
        self.code = code
        self.steam_id = steam_id
