import os
from pathlib import Path

DATA_DIR = Path(os.getenv("THRAX_DATA_DIR", "/data/thrax"))
UPLOAD_DIR = DATA_DIR / "uploads"
CLIP_DIR = DATA_DIR / "clips"
DB_PATH = DATA_DIR / "thrax.sqlite3"

for p in (DATA_DIR, UPLOAD_DIR, CLIP_DIR):
    p.mkdir(parents=True, exist_ok=True)

SECRET_KEY = os.getenv("THRAX_SECRET_KEY", "change-this-before-public-use")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
YOUTUBE_CLIENT_ID = os.getenv("YOUTUBE_CLIENT_ID", "")
YOUTUBE_CLIENT_SECRET = os.getenv("YOUTUBE_CLIENT_SECRET", "")
YOUTUBE_REDIRECT_URI = os.getenv("YOUTUBE_REDIRECT_URI", "")
