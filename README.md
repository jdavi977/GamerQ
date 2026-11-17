# Current Release

**v0.1.0**: P8 release 

https://github.com/MRU-COMP3504-F2026/GamerQ/tree/v0.1.0

# Communication Channel

https://discord.gg/bd3ac3Bfs

# Shared Google Folder

https://drive.google.com/drive/u/0/folders/0ANcltx6GIcL1Uk9PVA

# Documentation

The following documents prodive information on both using and developing GamerQ

- [User_Guide](docs/GamerQ%20User%20Manual.md)
- [Developer_Guide](docs/GamerQ%20Developer%20Guide.md)

# Project Members

Alistaire Sakundiak,
Mandeep Bal,
Sadman Shahryier,
John Lowen David,
Joshua Kuriakose

# Getting Started

### 1. Create and activate a virtual environment

**Windows (PowerShell)**

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

**Linux / macOS**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Install the pre-commit hooks

```bash
pre-commit install
```

This sets up Ruff to lint and format your code automatically on every commit.

### 4. Start the application

Create a `.env` file in the project root with your Steam API key:

```bash
STEAM_API_KEY=your_key_here
```
Alternatively, you can skip to Step 5 and read the alternative way to use the program.

### 4.1. Getting your Steam API Key

Log into Steam on a web browser, go to Steam Community, in the browser at the end of the URL type '/dev/apikey' and follow the steps shown on the screen. When it asks for a domain name, you can input any name into it.

**DO NOT SHARE YOUR STEAM API KEY WITH ANYONE!!**

After completing the previous steps, from the project root (with the venv activated), run:

main.py in VScode/prefered editor

OR

In console, in the venv location, type:

```bash
python -m main.py OR python3 -m main.py
```
### 5. Steps after starting main.py 

Locate your Steam ID in either the Steam App or web browser. Your Steam ID is in the profile section of Steam.

```bash
https://steamcommunity.com/profiles/17-digit-number-here/
```

Input your Steam ID and press Import Library Button

OR

Press Used Saved Data Button to use pre-existing data. This does not require you to generate a Steam API Key or use your Steam ID.

### 6. After inputting Steam ID

Wait until the program switches screen to the Home Page Screen

Estimated Time Using Import Library: 2-3 minutes

Estimated Time Using Saved Data: Instant

# Operational Use Cases and Features

## Import Steam Library
Users can enter their Steam ID to import their game library. The application retrieves game information through the Steam API. Imported games are displayed on the application’s Home and Library pages.

## View Game Library
Users can browse their imported Steam games on the application’s Library page.

## View Game Details
Users can select “View Details” for a game on the Home or Library page to view its individual game details. Once selected it opens the individual game’s detail page, which includes:

- Game cover image
- Game title
- Game description
- Playtime
- Completion progress
- Completion status
- Achievements

## Automatic Game Completion Classification
The application automatically evaluates an individual game’s completion by comparing the number of unlocked achievements to the total number of obtainable achievements.This information is used to determine the game’s completion progress and status.

## View Game Completion Progress and Status
Users can view their progress toward completing a game as a percentage, as well as an automatically assigned completion status (e.g., Incomplete, Complete, etc.).

## View Recently Played Games
Users can view their recently played Steam games on the application’s Home page.

## View Locked and Unlocked Achievements
Users can view a list of achievements for an individual game, including each achievement’s title, description, and unlock status on the game details page.
