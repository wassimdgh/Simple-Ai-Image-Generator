# Simple AI Image Generator

A minimal Flask web app that refines a text prompt via OpenRouter and generates an image via Stability.ai, then displays and lets you download it.

## Features
- Web UI with modern theme (centered form, preview, and download button)
- Prompt refinement via OpenRouter Chat Completions
- Image generation via Stability.ai (returns base64 and renders inline)
- .env-based secrets management (API keys not committed)

## Prerequisites
- Python 3.10+
- A GitHub account (to clone)
- API keys:
  - OPENROUTER_API_KEY (https://openrouter.ai/)
  - STABILITY_API_KEY (https://platform.stability.ai/)

## Setup

```bash
# 1) Clone
git clone https://github.com/wassimdgh/Simple-Ai-Image-Generator.git
cd Simple-Ai-Image-Generator

# 2) Create and activate a virtual env (Windows, PowerShell)
python -m venv venv
.\venv\Scripts\Activate.ps1

# 3) Install dependencies
pip install -r requirements.txt

# 4) Configure environment
copy .env.example .env
# Edit .env and set your keys
# OPENROUTER_API_KEY=...
# STABILITY_API_KEY=...

# 5) Run the web app
python app.py
# Open http://127.0.0.1:5000
```

If PowerShell blocks activation, run this just for the current shell and try again:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

## Notes
- Keys are never committed: `.env` is ignored; `.env.example` shows the required variables.
- If Stability.ai changes response structure, update `generate_image` in `app.py` accordingly.
- For terminal usage, `main.py` contains a CLI version.

## License
MIT
