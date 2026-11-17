# GAMERQ DEVELOPER GUIDE

# Table of Contents {#table-of-contents}

[Table of Contents](#table-of-contents)

[1\. Introduction](#1.-introduction)

[2\. Getting Started](#2.-getting-started)

[2.1 Obtaining the source code](#2.1-obtaining-the-source-code)

[2.2 Project Directory Structure](#2.2-project-directory-structure)

[2.3 Folder Descriptions](#2.3-folder-descriptions)

[2.4 Building and Setting Up GamerQ](#2.4-building-and-setting-up-gamerq)

[3\. Testing GamerQ](#3.-testing-gamerq)

[3.1 Automated Testing](#3.1-automated-testing)

[3.2 Manual Testing](#3.2-manual-testing)

[3.3 Adding New Tests](#3.3-adding-new-tests)

[4\. Contribution Workflow](#4.-contribution-workflow)

[5\. Building a Release](#5.-building-a-release)

[5.1 Before Making a Release](#5.1-before-making-a-release)

[5.2 Making the Release](#5.2-making-the-release)

[5.3 Checking the Release](#5.3-checking-the-release)

# 1\. Introduction {#1.-introduction}

This guide is intended to provide information to developers who wish to contribute to GamerQ’s development.

GamerQ has been developed using Python along with [CustomTkinter](https://customtkinter.tomschimansky.com/), [FastAPI](https://fastapi.tiangolo.com/) and [Uvicorn](https://uvicorn.dev/). The application uses the frontend components to communicate with the backend that primarily handles the game retrieval data, processing and other tasks.

Before further involvement, developers should understand the project structure, testing, and contributions before making any changes to GamerQ.

# 2\. Getting Started {#2.-getting-started}

## 2.1 Obtaining the source code {#2.1-obtaining-the-source-code}

GamerQ’s source code is both hosted and available on GitHub

To retrieve the source code:

1. Install Git  
2. Open the Git terminal  
3. Clone the repository  
   1. git clone [https\://github.com/MRU-COMP3504-F2026/GamerQ.git](https://github.com/MRU-COMP3504-F2026/GamerQ.git)  
4. Locate the directory where GamerQ was cloned

## 2.2 Project Directory Structure {#2.2-project-directory-structure}

The following is a directory layout of GamerQ. This should mirror an up-to-date version of GamerQ from the repository

* GamerQ   
  * .github/workflows  
  * Backend  
    * Api\_server.py  
    * Completion\_classifer.py  
    * Game\_data.py  
    * Json\_storage.py  
    * Steam\_api.py  
    * Steam\_data\_convert.py  
    * steam\_errors.py  
  * Data  
    * Achievements  
      * 550.json  
    * Achievements.json  
    * Completion\_staut.json  
    * Games.json  
    * library.json  
  * Frontend  
    * Components  
      * Game\_details.py  
      * home.py  
      * Libraries.py  
      * Reusable\_elements.py  
      * theme.py  
    * app.py  
    * start\_ui.py  
  * Tests  
    * Backend  
      * Test\_api\_server.py  
      * Test\_competion\_classifier.py  
      * Test\_steam\_api.py  
      * test\_storage.py  
  * .gitignore  
  * .pre-commit-config.yaml  
  * README.md  
  * main.py  
  * Pyporject.toml  
  * Requirements.txt  
  * .env \- This file is required to import Steam library Data. See User Manual for more details

## 2.3 Folder Descriptions {#2.3-folder-descriptions}

| Folder | Description |
| :---- | :---- |
| GamerQ/ | Root folder that has readme, config files, and main script to launch GamerQ |
| backend/ | Backend logic including Steam API integration, data processing and completion classifier |
| frontend/ | Contains the main application interface and the Import Screen |
| frontend/components | Contains UI components such as Home Page, View Details Page, Library Screen and reusable UI elements  |
| tests | Automated testing used for verifying GamerQ’s functionality |
| tests/backend | Automated testing used for verifying GamerQ’s backend functionality |
| data | Contains JSON files that stores Library data and completion statuses |
| data/achievements | Contains JSON file for testing achievement functions |
| docs/ | Contains user manual, developer guide and other documentation |

## 2.4 Building and Setting Up GamerQ {#2.4-building-and-setting-up-gamerq}

1. Install Python 3.11 or 3.13  
2. Clone GamerQ repository  
3. Locate where GamerQ has been cloned  
4. Create a virtual environment in the GamerQ directory  
   1. Open a terminal window and type: python \-m venv .venv  
5. Activate the virtual environment  
   1. \\.venv\\Scripts\\Activate.ps1  
6. Install requirements  
   1. In a terminal window run the following command: python \-m pip install \-r requirements.txt  
7. Configure the .env file  
   1. See the User Manual for more information/instructions  
8. Start GamerQ  
   1. In a terminal window type the following command: python main.py

# 3\. Testing GamerQ {#3.-testing-gamerq}

Before submitting changes to GamerQ, developers should create and run tests to verify that their changes function as intended and do not negatively affect existing functionality of the application.

Developers are encouraged to utilize both Automated and Manual testing.

## 3.1 Automated Testing {#3.1-automated-testing}

GamerQ uses [pytest](https://docs.pytest.org/en/stable/) as its automated testing framework.

To run the automated tests:

1. Open a terminal in the GamerQ project directory.  
2. Ensure that the virtual environment is activated and all required dependencies are installed. Instructions on how to do this can be found in the README.md.  
3. Execute the following command in the terminal: python \-m pytest or py \-m pytest

Automated tests should cover core components of GamerQ, including, but not limited to, game data processing, completion status calculations, and completion status classification.

Wherever possible, developers should use mock data to simulate Steam API responses as opposed to making unnecessary requests to the live Steam API. This allows tests to run consistently without relying on external services.

## 3.2 Manual Testing {#3.2-manual-testing}

Developers should manually test the application to verify its primary features function as intended.

To perform manual testing:

1. Launch GamerQ using the instructions provided in the User Manual.  
2. Import a Steam library or load previously saved data.  
3. Navigate through the Home and Library pages to verify that game information displays correctly.  
4. Open the View Details page for individual games and verify that game, achievement, and completion information displays correctly.  
5. Test any new or modified functionality to confirm it behaves as expected.  
6. Verify that changes have not introduced new issues with existing features.

Any issues discovered during testing should be documented in the project’s GitHub issue tracker.

## 3.3 Adding New Tests {#3.3-adding-new-tests}

Tests use pytest and live in \`tests/\`

- \`tests/backend/\` tests code in \`backend/\`  
- \`tests/frontend/\` tests code in \`frontend/\`


One test file per module, named \`test\_module.py\` and placed in the matching folder (\`backend/steam\_api.py \-\> \`tests/backend/test\_steam\_api.py\`). If there is an existing file already, add to it.

For naming follow PEP 8 style guide (lowercase with underscores). (\`test\_condition\_result\` ex) \`test\_success\_returns\_steam\_json\`.

Add docstrings to each test, this includes a one-line summary, then a \`Given:\` and \`Expect\` line. Given: any inputs and conditions you create before calling the function.  
Expect: write what the \`assert\` checks for.

Rules:

- Never call the SteamAPI. Instead replace \`httpx.get\` with a fake using monkeypatch (\`tests/backend/test\_steam\_api.py\` for reference)  
- Use \`@pytest.mark.parametrize\` to run one test on several inputs (\`tests/backend/test\_steam\_api.py\` for reference)

To check your test: run \`pytest tests/backend/test\_module.py \-v\`.

# 4\. Contribution Workflow {#4.-contribution-workflow}

For contributing to GamerQ’s development, please follow and adhere to the procedure listed below: 

1. Review current GitHub Issues \- to avoid duplicating existing Issues that have not been resolved  
2. Create a new Github Issue for the task, feature or knowledge acquisition only if there is no pre-existing GitHub Issue  
3. Create a separate feature branch or bug fix branch  
4. Implement the changes you have made on to the branch you have created  
5. Add or update tests in the Tests directory  
6. Verify that the application is working as intended prior to submitting a Pull Request (PR)  
7. Submit a PR (base: main, compare: feature or fix branch)  
   1. In the PR description, provide a brief explanation of what the branch adds, fixes, removes or adjusts  
   2. At the end of the description, reference the associated GitHub Issue number so that when it merges it automatically closes the associated GitHub Issue  
      1. Ex. Closes \#001  
      2. In the event that an Issue was forgotten to be closed, manually locate the issue and close it  
8. Resolve any outstanding comments or merge conflicts prior to merging on to the main branch

# 5\. Building a Release {#5.-building-a-release}

A release of GamerQ is just a tagged version of the main branch on GitHub. We don’t have anything set up to do this automatically. CI only runs the tests, so all of the steps below have to be done by hand.

## 5.1 Before Making a Release {#5.1-before-making-a-release}

1. Merge all finished pull request into main and make sure the tests pass on GitHub  
2. Choose a version number in the format: vX.Y.Z:  
- Increase X for big changes that break older versions  
- Increase Y when new features are added  
- Increase Z for bug fixes only  
  GamerQ doesn’t store a version number in its code, so you only need to update it in the    README.  
3. Update the User Manual and Developer Guide so they match the current version. Mark any unfinished features as Work in Progress.  
   

## 5.2 Making the Release {#5.2-making-the-release}

Run the following commands from the GamerQ folder, replacing XYZ with your version number:

git checkout main  
git pull  
git tag \-a vX.Y.Z \-m "GamerQ vX.Y.Z"  
git push origin vX.Y.Z

Next, go to the GamerQ page on GitHub and click “Releases”, then “Draft a new release”. Pick the tag you just made with the commands above, write a few notes about what changes and click “Publish release”.

## 5.3 Checking the Release {#5.3-checking-the-release}

Once the release is published, check that it works:

1. Download the release into a new folder, set it up using the steps in section 2.3 and run “python \-m pytest”  
2. Start the app with “python main.py”. Click “Use Saved Data” and make sure the Home, Library, and View Details pages work.

If something is broken, fix it and make a new release with the last number increased by one. For example v0.1.0 becomes v0.1.1.