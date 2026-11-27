from typing import Literal
from pydantic import BaseModel, Field


class ResearchConstraints(BaseModel):
    topic: str = Field(
        description="Research topic to search for"
    )

    year_operator: Literal[
        "before", "after", "exact", "any"
    ] = "any"

    year: int | None = None

    citation_operator: Literal[
        "min", "max", "approx", "any"
    ] = "any"

    citation_count: int | None = None

    explanation_sentences: int | None = None


class Paper(BaseModel):
    id: str
    title: str
    authors: list[str]
    publication_year: int
    citation_count: int
    citation_source: str
    url: str
    abstract: str | None = None


class ResearchDecision(BaseModel):
    paper_id: str | None = None
    explanation: str
    found: bool


class ResearchResult(BaseModel):
    found: bool
    constraints: ResearchConstraints
    paper: Paper | None = None
    explanation: str
    tool_calls: int = 0
    execution_error: str | None = None
