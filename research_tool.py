import os
import httpx

from models import Paper, ResearchConstraints

OPENALEX_URL = "https://api.openalex.org/works"


def reconstruct_abstract(index: dict | None) -> str | None:
    if not index:
        return None

    positions = [
        (position, word)
        for word, occurrences in index.items()
        for position in occurrences
    ]

    positions.sort()
    return " ".join(word for _, word in positions)


def matches_constraints(
    paper: Paper,
    constraints: ResearchConstraints
) -> bool:

    year = paper.publication_year
    citations = paper.citation_count

    if constraints.year is not None:
        if constraints.year_operator == "before":
            if year >= constraints.year:
                return False

        elif constraints.year_operator == "after":
            if year <= constraints.year:
                return False

        elif constraints.year_operator == "exact":
            if year != constraints.year:
                return False

    if constraints.citation_count is not None:
        target = constraints.citation_count

        if constraints.citation_operator == "min":
            if citations < target:
                return False

        elif constraints.citation_operator == "max":
            if citations > target:
                return False

        elif constraints.citation_operator == "approx":
            tolerance = max(10, round(target * 0.10))
            if abs(citations - target) > tolerance:
                return False

    return True


def convert_paper(data: dict) -> Paper | None:
    year = data.get("publication_year")
    title = data.get("display_name")
    paper_id = data.get("id")

    if not title or not year or not paper_id:
        return None

    authors = [
        item["author"]["display_name"]
        for item in data.get("authorships", [])
        if item.get("author", {}).get("display_name")
    ]

    abstract = reconstruct_abstract(
        data.get("abstract_inverted_index")
    )

    return Paper(
        id=paper_id,
        title=title,
        authors=authors,
        publication_year=year,
        citation_count=data.get("cited_by_count", 0),
        citation_source=paper_id,
        url=data.get("doi") or paper_id,
        abstract=abstract
    )


async def search_openalex(
    query: str,
    constraints: ResearchConstraints
) -> list[Paper]:

    api_key = os.getenv("OPENALEX_API_KEY")

    params = {
        "search": query,
        "per_page": 50
    }

    if api_key:
        params["api_key"] = api_key

    async with httpx.AsyncClient(timeout=20.0) as client:
        response = await client.get(
            OPENALEX_URL,
            params=params
        )

        response.raise_for_status()
        data = response.json()

    matches = []

    for item in data.get("results", []):
        paper = convert_paper(item)

        if paper is None:
            continue

        if matches_constraints(paper, constraints):
            matches.append(paper)

    return matches
