from models import Paper, ResearchConstraints
from research_tool import matches_constraints


sample_paper = Paper(
    id="test-paper",
    title="Example Research Paper",
    authors=["Example Author"],
    publication_year=2023,
    citation_count=150,
    citation_source="https://openalex.org/example",
    url="https://example.org/paper"
)


def test_valid_constraints():
    constraints = ResearchConstraints(
        topic="AI",
        year_operator="after",
        year=2022,
        citation_operator="min",
        citation_count=100
    )

    assert matches_constraints(
        sample_paper, constraints
    ) is True


def test_reject_wrong_year():
    constraints = ResearchConstraints(
        topic="AI",
        year_operator="before",
        year=2022
    )

    assert matches_constraints(
        sample_paper, constraints
    ) is False


def test_reject_insufficient_citations():
    constraints = ResearchConstraints(
        topic="AI",
        citation_operator="min",
        citation_count=200
    )

    assert matches_constraints(
        sample_paper, constraints
    ) is False


def test_exact_year():
    constraints = ResearchConstraints(
        topic="AI",
        year_operator="exact",
        year=2023
    )

    assert matches_constraints(
        sample_paper, constraints
    ) is True


def test_approximate_citations():
    constraints = ResearchConstraints(
        topic="AI",
        citation_operator="approx",
        citation_count=160
    )

    assert matches_constraints(
        sample_paper, constraints
    ) is True


def test_maximum_citations():
    constraints = ResearchConstraints(
        topic="AI",
        citation_operator="max",
        citation_count=100
    )

    assert matches_constraints(
        sample_paper, constraints
    ) is False
