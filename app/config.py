import os

from dotenv import load_dotenv

load_dotenv()

GITHUB_USERNAME: str = os.getenv("GITHUB_USERNAME", "narayanmohonto2456-afk")
GITHUB_TOKEN: str = os.getenv("GITHUB_TOKEN", "").strip()
ALLOWED_ORIGINS: list[str] = [
    o.strip()
    for o in os.getenv("ALLOWED_ORIGINS", "http://localhost:5173").split(",")
    if o.strip()
]
CACHE_TTL_SECONDS: int = int(os.getenv("CACHE_TTL_SECONDS", "300"))