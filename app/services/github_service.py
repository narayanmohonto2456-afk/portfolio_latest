from pathlib import Path

import httpx
from cachetools import TTLCache
from fastapi import HTTPException
from pydantic import TypeAdapter

from app.config import GITHUB_USERNAME, GITHUB_TOKEN, CACHE_TTL_SECONDS
from app.schemas.github import GitHubProfile, GitHubRepo

_cache: TTLCache = TTLCache(maxsize=50, ttl=CACHE_TTL_SECONDS)
_portfolio_repos = TypeAdapter(list[GitHubRepo]).validate_json(
    Path(__file__).with_name("portfolio_repos.json").read_bytes()
)

def _headers() -> dict:
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if GITHUB_TOKEN:
        headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"
    return headers

async def _get(path: str) -> dict | list:
    if path in _cache:
        return _cache[path]

    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            resp = await client.get(f"https://api.github.com{path}", headers=_headers())
        except httpx.RequestError:
            raise HTTPException(status_code=502, detail="Could not reach GitHub API")

    if resp.status_code == 404:
        raise HTTPException(status_code=404, detail="GitHub user not found")
    if resp.status_code in (403, 429):
        raise HTTPException(status_code=429, detail="GitHub rate limit hit — add GITHUB_TOKEN to .env")
    if resp.status_code != 200:
        raise HTTPException(status_code=502, detail=f"GitHub API error {resp.status_code}")

    data = resp.json()
    _cache[path] = data
    return data

async def get_profile() -> GitHubProfile:
    raw = await _get(f"/users/{GITHUB_USERNAME}")
    return GitHubProfile(**{k: raw.get(k) for k in GitHubProfile.model_fields})

async def get_repos() -> list[GitHubRepo]:
    path = f"/users/{GITHUB_USERNAME}/repos?per_page=100&sort=updated&type=owner"
    try:
        raw = await _get(path)
    except HTTPException as error:
        if GITHUB_USERNAME.lower() != "narayanmohonto2456-afk" or error.status_code not in (429, 502):
            raise
        raw = [repo.model_dump() for repo in _portfolio_repos]
        _cache[path] = raw

    repos = [r for r in raw if not r.get("fork")]
    # sort: highest stars first, then most recently updated
    repos.sort(key=lambda r: r.get("updated_at", ""), reverse=True)
    repos.sort(key=lambda r: r.get("stargazers_count", 0), reverse=True)
    return [GitHubRepo(**{k: r.get(k) for k in GitHubRepo.model_fields}) for r in repos]
