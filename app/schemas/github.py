from pydantic import BaseModel


class GitHubProfile(BaseModel):
    login: str
    name: str | None = None
    bio: str | None = None
    location: str | None = None
    company: str | None = None
    blog: str | None = None
    avatar_url: str
    html_url: str
    public_repos: int
    followers: int
    following: int
    created_at: str


class GitHubRepo(BaseModel):
    id: int
    name: str
    full_name: str
    description: str | None = None
    html_url: str
    language: str | None = None
    stargazers_count: int
    forks_count: int
    topics: list[str] = []
    updated_at: str
    homepage: str | None = None