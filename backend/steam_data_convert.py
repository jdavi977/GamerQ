from backend.steam_api import retrieve_owned_games
from backend.game_data import Game
from backend.json_storage import save_games

def import_lib(steam_id: str):
    data = retrieve_owned_games(steam_id)

    lib_games = data.get('response', {}).get('games', [])

    games = []

    for x in lib_games:
        game = Game(
            app_id = x['appid'],
            name = x.get('name', 'Unknown Game'),
            platform = 'steam',
            playtime = x.get('playtime_forever', 0),
            icon_url = x.get('img_icon_url')
        )

        games.append(game)

    save_games(games)

    return games