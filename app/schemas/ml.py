from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

IssueLabel = Literal["bug", "feature request", "documentation"]


class IssueInput(BaseModel):
    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=300)]
    description: str = Field(default="", max_length=12_000)


class IssuePrediction(BaseModel):
    model_config = ConfigDict(protected_namespaces=("model_validate", "model_dump"))

    label: IssueLabel | None
    score: float = Field(ge=0, le=1)
    model_version: str = "issue-tfidf-v1"
