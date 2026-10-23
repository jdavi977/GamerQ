# Communication Channel

https://discord.gg/bd3ac3Bfs

# Shared Google Folder

https://drive.google.com/drive/u/0/folders/0ANcltx6GIcL1Uk9PVA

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

### 4. Start the backend

Create a `.env` file in the project root with your Steam API key:

```
STEAM_API_KEY=your_key_here
```

Then, from the project root (with the venv activated), run:

```bash
uvicorn backend.api_server:app --reload
```

