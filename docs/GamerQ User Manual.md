# GAMERQ USER MANUAL

# Table of Contents {#table-of-contents}


**Table of Contents**

- [1. Introduction](#1-introduction)
- [2. Getting Started](#2-getting-started)
  - [2.1 System requirements for GamerQ](#21-system-requirements-for-gamerq)
  - [2.2 Installing GamerQ](#22-installing-gamerq)
  - [2.3 Installing Python](#23-installing-python)
  - [2.4 Installing Dependencies](#24-installing-dependencies)
  - [2.5 Configuring the Steam API](#25-configuring-the-steam-api)
  - [2.6 Running GamerQ](#26-running-gamerq)
- [3. Using GamerQ](#3-using-gamerq)
  - [3.1 Importing Your Steam Library](#31-importing-your-steam-library)
  - [3.2 Using Previously Saved Data](#32-using-previously-saved-data)
  - [3.3 Browsing Home Page](#33-browsing-home-page)
  - [3.4 Browsing Library](#34-browsing-library)
  - [3.5 Browsing View Details Page](#35-browsing-view-details-page)
  - [3.6 Game Completion Tracking](#36-game-completion-tracking)
  - [3.7 Game Recommendation System (Work in Progress)](#37-game-recommendation-system-work-in-progress)
- [4. Troubleshooting and Bug Reporting](#4-troubleshooting-and-bug-reporting)
  - [4.1 How to Report a Bug](#41-how-to-report-a-bug)
  - [4.2 Known Bugs and Limitations](#42-known-bugs-and-limitations)


# 1\. Introduction {#1.-introduction}

GamerQ is a semi-automatic game backlog and recommendation system, a Python-based desktop application that is designed to assist gamers with tracking their completed games, monitoring game progression, organizing their video game libraries and recommending games to play from their backlog or unowned titles. 

GamerQ currently utilizes Steam integration, allowing users to import their Steam library to see details of their owned games. This includes playtime, locked and unlocked achievements, percentage of achievements collected, completion status of a game based on GamerQ’s predetermined algorithm and various other statistics.

The goal of GamerQ is to easily help gamers manage their large game collections automatically and to offer suggestions of games that GamerQ believes the gamer would enjoy based on previously completed games.

# 2\. Getting Started {#2.-getting-started}

## 2.1 System requirements for GamerQ {#2.1-system-requirements-for-gamerq}

Prior to installing GamerQ, please make sure that the following criteria are met:

* Operating System: Windows 11  
* Installed Python Version: 3.11  
* Git/GitHub Desktop: Only required if you are cloning the repository  
* Internet Connection: Necessary for retrieving library data from Steam  
* Steam Account: A valid public Steam account  
* Steam Web API Key: Required to import Steam library data (Currently)

## 2.2 Installing GamerQ {#2.2-installing-gamerq}

1. Navigate to the GamerQ GitHub repository.  
2. Once there select the ‘Code’ button.   
3. Select Download Zip

Alternatively, you can clone the repository instead:

1. Navigate to the GamerQ GitHub repository  
2. Once there select the ‘Code’ button  
3. Copy the link shown in the HTTP section  
4. In the Git console use the command  
   1. git clone paste\_link\_here

## 2.3 Installing Python {#2.3-installing-python}

Download the required version of Python by visiting this website: [https\://www\.python.org/downloads/](https://www.python.org/downloads/)

Once installed, verify the installation by opening Command Prompt or Windows Powershell and running the following command:

* python –version

A verified result will display the installed version of Python in the terminal

## 2.4 Installing Dependencies {#2.4-installing-dependencies}

Open a terminal window, Command Prompt or Windows Powershell, in the folder location of GamerQ.

Create a virtual environment. In the terminal window type the following command:

* python \-m venv .venv

Please Note: The virtual environment is designed to install dependencies in only that environment and not your whole computer. 

Once completed, you must activate the virtual environment in the terminal window. Type the following command: 

* .\\.venv\\Scripts\\Activate.ps1

When you see ‘(venv)’ to the left, that signals that you are in the virtual environment.

In the virtual environment, install the required dependencies of GamerQ by typing the following command.

* pip install \-r requirements.txt

## 2.5 Configuring the Steam API {#2.5-configuring-the-steam-api}

Please ensure that you have a valid Steam account and are logged in for the following steps

Navigate to the following link: [https\://steamcommunity.com/dev/apikey](https://steamcommunity.com/dev/apikey)

Follow the steps posted on the website to retrieve your Steam API key

When asked for a domain name, any name can work.

In the GamerQ folder, create a .env file

Inside the .env file, place your Steam API key in here as shown below

STEAM\_API\_KEY \= \#\#\#\#\#\#\#\#\#\#\#\#\#\#\#\#\#\#\#\#\#\#\#\#\#

Once completed, save the file

Please Note: Do not share your Steam API key with anyone or commit the .env file to GitHub. GamerQ already ignores committing .env files.

## 2.6 Running GamerQ {#2.6-running-gamerq}

To run GamerQ, you can use either of the following methods

1. Open a terminal window, Command Prompt or Windows Powershell, in the GamerQ folder  
2. Ensure the virtual environment is active (See Installing Dependencies Section)  
3. Type the following command: python main.py  
4. Wait until the GamerQ Import window appears

Alternatively,

1. Open the GamerQ folder in your preferred code editor  
   1. We recommend [Visual Studio Code](https://code.visualstudio.com/)  
2. Locate main.py in the GamerQ folder  
3. Select main.py  
4. Run main.py in Visual Studio Terminal by pressing the Run button located at the top right  
   1. Visual Studio code may ask if you trust this project. In this case, trust the project to continue

Please Note: GamerQ automatically starts a local FastAPI backend as a startup process and automatically closes it once the application is closed.

# 3\. Using GamerQ {#3.-using-gamerq}

## 3.1 Importing Your Steam Library {#3.1-importing-your-steam-library}

When GamerQ initially launches:

1. Find the Steam ID input field  
2. Enter your 17-digit Steam ID  
   1. 17-digit ID is found in the profile section of both Steam web URL and Steam App  
   2. EX. steamcommunity.com/profiles/\#\#\#\#\#\#\#\#\#\#\#\#\#\#\#\#\#/  
3. Select Import Steam Library  
4. Wait for GamerQ to retrieve your Steam Library data  
5. Once done, GamerQ will automatically proceed to the main application

## 3.2 Using Previously Saved Data {#3.2-using-previously-saved-data}

If you have previously imported Steam Data in GamerQ or want to test GamerQ without a Steam API key:

1. Launch GamerQ (See Running GamerQ section)  
2. Select Use Saved Data  
3. GamerQ will load its existing data without performing the library import

## 3.3 Browsing Home Page {#3.3-browsing-home-page}

Once GamerQ has finished importing and loading the data, you will be placed into the Home Page screen.

This page shows the following:

* Recently Played Games  
  * Displays achievement progression through a percentage and a visual progress bar.  
  * Provides a clickable View Details button to access more information about a game.  
* Recommended Games (Work in Progress)  
  * Displays personalized game recommendations from both the user’s existing Steam library and games they do not currently own, based on the genres of previously completed games.  
* Analytics (Work in Progress)  
  * Displays the user’s six most-played games.  
  * Displays the total playtime of all six games.  
  * Displays the individual playtime of each game.

## 3.4 Browsing Library {#3.4-browsing-library}

The Library Page page displays all games imported from the user’s Steam library, organized alphabetically by game title.

Each game is displayed in an individual card containing the following information:

* Game Cover.  
* Game Title.  
* The percentage of achievements unlocked, along with a visual progress bar.

Users can select View Details for each game to access that game’s additional information.

## 3.5 Browsing View Details Page {#3.5-browsing-view-details-page}

GamerQ provides an individual details page for each game in the user’s Steam library. The information displayed on this page is dependent on the Steam data available for each game.

To access this page:

1. Navigate to the Home Page or Library Page  
2. Locate the game you wish to view.  
3. Select View Details to open the selected game’s information.

The View Details page displays the following information:

* Game Information  
  * Displays the game’s title and cover image.  
  * Displays the game’s genre(s). (Work in Progress)  
  * Provides a brief description of the game.  
  * Displays the user’s total playtime for the selected game.  
  * Displays the percentage of achievements unlocked.  
  * Displays the date the game was last played.


* Completion Status  
  * Displays the game’s automatically determined completion status based on GamerQ’s completion classification system.


* Achievement Information  
  * Displays a scrollable list of individual achievements, including their names and descriptions.  
  * Uses visual indicators to distinguish between locked and unlocked achievements.

* Game Library Sidebar  
  * Displays the user’s Steam library in alphabetical order.  
  * Allows users to select a game from the list to view its details without returning to the Home Page or Library Page.

## 3.6 Game Completion Tracking {#3.6-game-completion-tracking}

GamerQ automatically tracks game completion based on the user’s unlocked achievements for each game.

The application calculates achievement progression by dividing the number of unlocked achievements by the total number of obtainable achievements, then converts the result into a percentage.

GamerQ uses the following criteria to determine a game’s completion status:

* Incomplete: Less than 80% of achievements unlocked.  
* Likely Complete: 80%-99% of achievements unlocked.  
* Complete: 100% of achievements unlocked.  
* Manual Review: Games with insufficient achievement data to determine completion.

These classifications help users keep track of which games they have competed and which games may require additional progress.

**Manual Completion Status (Work in Progress)**

Users will also be able to manually change a game’s completion status if they believe the automatically calculated status does not accurately reflect their progress.

When a user manually selects a completion status, it will override GamerQ’s calculated status. If no manual status is selected, GamerQ will continue displaying the automatically calculated status.

## 3.7 Game Recommendation System (Work in Progress) {#3.7-game-recommendation-system-(work-in-progress)}

GamerQ provides personalized game recommendations based on the user’s completed games and their associated genres. The application compares the genres of completed games to identify other games the user may enjoy.  
   
GamerQ is designed to display five recommended games on the Home Page:

* Games in the User’s Library: If the user has incomplete games, three recommendations will be selected from their existing Steam library to encourage users to explore their backlog.  
* Games Outside the User’s LIbrary: Two recommendations will be selected from games the user does not currently own, allowing them to discover new titles.

# 4\. Troubleshooting and Bug Reporting {#4.-troubleshooting-and-bug-reporting}

| Issues | Cause | Potential Solution |
| :---- | :---- | :---- |
| GamerQ doesn’t launch | Possibly an incorrect version of python installed or missing packages | Verify the version that is installed and check for all needed dependencies |
| Python command not working | The command is unrecognized or was not added to PATH | Reinstall Python and ensure the option to add Python to PATH is selected |
| Steam library does not import | Incorrect Steam ID or private Steam profile | Make sure that the correct Steam profile or ID is being used |
| Steam API authentication fails | Missing or invalid Steam API key | Verify that the `.env` file exists and has a valid steam API key |
| Games are missing from the library | Import from steam did not go right or the actual game information is unavailable | Attempt to import the Steam library again or use previously saved data. Use placeholders where needed. |
| Achievement information is unavailable or not showing up due to an error | The selected game does not provide achievement information through Steam, or could just be a UI issue | Review the UI and make sure there are no lingering bugs, or check whether the game supports Steam achievements |
| Game cover images fail to load | Poor network connection or an image retrieval error | Check internet if that's the issue, and/or restart GamerQ as it could be a cosmetic error |
| GamerQ application displays unexpected information | Incomplete or unavailable Steam game data | Verify the information available through Steam and refer to the Known Bugs and Limitations section |

## 4.1 How to Report a Bug {#4.1-how-to-report-a-bug}

Bug Report Template  
[https\://github.com/MRU-COMP3504-F2026/GamerQ/issues](https://github.com/MRU-COMP3504-F2026/GamerQ/issues) \-\> New Issue \-\> Bug Report 

## 4.2 Known Bugs and Limitations {#4.2-known-bugs-and-limitations}

Current limitations of GamerQ to consider are the following:

* Steam API request limits can affect the speed of retrieving the data  
  * It can also affect the amount of information retrieved  
* Some Steam games do not have achievement data and are automatically marked as incomplete  
* Features like manual review and recommended games are currently not available and under development  
* GamerQ only supports Steam integration currently and does not allow for games outside of Steam to be imported

Existing Bugs of GamerQ:

* Some laptop computers may have the the description of games in the View Details page cropped.Link to issue: [https\://github.com/MRU-COMP3504-F2026/GamerQ/issues/190](https://github.com/MRU-COMP3504-F2026/GamerQ/issues/190)   
* In some cases, clicking on a games View Details button in either the library or home page can duplicate the containers. Link to issue: [https\://github.com/MRU-COMP3504-F2026/GamerQ/issues/191](https://github.com/MRU-COMP3504-F2026/GamerQ/issues/191)   
* On Linux systems, in the View Details page the star symbol beside an achievement can sometimes be missing and replaced with text. Link to issue: [https\://github.com/MRU-COMP3504-F2026/GamerQ/issues/192](https://github.com/MRU-COMP3504-F2026/GamerQ/issues/192) 

For current bug reports, issues and their status, refer to section 4.1 of the User Manual for instructions and its location
