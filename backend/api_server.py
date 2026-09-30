from fastapi import FastAPI
from backend.steam_data_convert import import_lib

app = FastAPI()

@app.get('/')
def home():
    return{
        'message': 'Game Backlog API Running'
    }

@app.get('/steam/library/{steam_id}')
def get_steam_library(steam_id: str):
    games = import_lib(steam_id)

    return{
        'steam_id': steam_id,
        'game_count': len(games),
        'games': games
    }