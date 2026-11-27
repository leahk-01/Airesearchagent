import os
from dataclasses import dataclass, field
from constraint_validator import validate_citation_constraints

from dotenv import load_dotenv
from pydantic_ai import Agent, RunContext
from pydantic_ai.usage import UsageLimits

from models import (
    Paper,
    ResearchConstraints,
    ResearchDecision,
    ResearchResult
)
from research_tool import search_openalex

load_dotenv()

MODEL_NAME = os.getenv(
    "LLM_MODEL",
    "google:gemini-3.5-flash-lite"
)


# Agent 1: Extract user constraints
parser_agent = Agent(
    MODEL_NAME,
    output_type=ResearchConstraints,
    instructions="""
You extract research paper search constraints.

Extract:
- research topic
- publication year requirement
- citation count requirement
- requested explanation length, if specified

Rules:
- "before 2021" means year < 2021
- "after 2022" means year > 2022
- "in 2024" means year == 2024
- "at least 100" means citations >= 100
- "more than 500" means citations >= 501
- "fewer than 100" means citations <= 99
- "at most 100" means citations <= 100
- "approximately 500" uses citation_operator approx

For no year/citation requirement, use operator "any".
Do not invent missing constraints.
Never invent papers.
Return the appropriate structured data.
"""
)


@dataclass
class ResearchDependencies:
    constraints: ResearchConstraints
    papers: dict[str, Paper] = field(default_factory=dict)
    tool_calls: int = 0
    search_errors: list[str] = field(default_factory=list)


# Agent 2: Research and select papers
research_agent = Agent(
    MODEL_NAME,
    deps_type=ResearchDependencies,
    output_type=ResearchDecision,
    instructions="""
You are Research Scout, an academic research assistant.

You MUST use the search_papers tool before making a decision.

Workflow:
1. Read the provided research constraints.
2. Search for relevant academic papers.
3. Inspect the tool's returned candidates.
4. If needed, try an alternative search phrase.
5. Select the strongest relevant candidate.
6. Return its exact paper_id and an evidence-based explanation.

Rules:
- Only select paper IDs provided by the tool.
- Never invent paper IDs, titles, citations or authors.
- Never disregard publication-year or citation constraints.
- Prefer papers with titles and abstracts closely related to the topic.
- Never infer a paper's contribution from its title alone
  when no abstract or description is available.
- If the evidence is insufficient, explain the limitation.
- If no suitable paper is found, return found=false
  and paper_id=null.
- Do not claim that the whole literature has been searched.
- If the user requested a number of explanation sentences,
  follow that request.
  
search rules:  
- Search at most three times.
- If a relevant candidate satisfies all constraints,
  select it immediately.
- Do not keep searching for a better paper when a
  sufficiently relevant paper has already been found.
- If the search budget is exhausted, stop searching.
- Use the candidates already retrieved.
- If no relevant candidate exists, return found=false.
"""
)


@research_agent.tool
async def search_papers(
    ctx: RunContext[ResearchDependencies],
    query: str
) -> list[dict]:
    """
    Search OpenAlex for research papers matching a topic.
    Return papers satisfying the user's year and citation
    constraints.
    """

    ctx.deps.tool_calls += 1

    print(f"[TOOL CALL {ctx.deps.tool_calls}] Searching OpenAlex...", flush=True)
    print(f"Search query: {query}", flush=True)

    # Limit additional searches to control API usage.
    if ctx.deps.tool_calls > 3:
        return [{
            "status": "search_limit_reached",
            "message": (
                "No additional searches are allowed. "
                "Select from previously retrieved candidates "
                "or return found=false."
            )
        }]

    try:
        papers = await search_openalex(
            query=query,
            constraints=ctx.deps.constraints
        )


    except Exception as exc:
        ctx.deps.search_errors.append(str(exc))
        return []

    for paper in papers:
        ctx.deps.papers[paper.id] = paper

    print(f"[TOOL RESULT] Found {len(papers)} matching papers.", flush=True)
    # Return a compact representation to the LLM.
    return [
        {
            "id": paper.id,
            "title": paper.title,
            "year": paper.publication_year,
            "citations": paper.citation_count,
            "authors": paper.authors[:5],
            "abstract": (
                paper.abstract[:1200]
                if paper.abstract else None
            ),
            "source": paper.citation_source
        }
        for paper in papers[:15]
    ]


async def run_research(user_request: str) -> ResearchResult:

    # Step 1: Extract constraints with the parser LLM.
    print("[STEP 1] Extracting research constraints...", flush=True)

    parsed = await parser_agent.run(user_request)
    constraints = parsed.output

    constraints = validate_citation_constraints(
        user_request,
        constraints
    )

    print("[STEP 1] Constraints extracted successfully:", flush=True)
    print(constraints.model_dump_json(indent=2))

    # Step 2: Create per-run state.
    dependencies = ResearchDependencies(
        constraints=constraints
    )

    # Step 3: Ask the research agent to search and decide.
    research_prompt = (
        f"Original request: {user_request}\n"
        f"Constraints:\n"
        f"{constraints.model_dump_json(indent=2)}"
    )

    print("[STEP 2 begins ] Starting research agent...", flush=True)

    try:
        decision_run = await research_agent.run(
            research_prompt,
            deps=dependencies,
            usage_limits=UsageLimits(
                request_limit=6,
                tool_calls_limit=3
            )
        )

    except Exception as exc:

        print(
            f"[RESEARCH ERROR] {type(exc).__name__}: {exc}",
            flush=True
        )

        return ResearchResult(
            found=False,
            constraints=constraints,
            explanation="Research execution failed.",
            tool_calls=dependencies.tool_calls,
            execution_error=str(exc)
        )
    print("[STEP 2  finish] Research agent completed.", flush=True)

    decision = decision_run.output

    # Step 4: Require real tool evidence.
    selected = dependencies.papers.get(
        decision.paper_id or ""
    )

    if dependencies.tool_calls == 0:
        return ResearchResult(
            found=False,
            constraints=constraints,
            explanation="The research tool was not called.",
            tool_calls=0
        )

    # Step 5: Reject unknown paper IDs.
    if not decision.found or selected is None:
        message = decision.explanation

        if dependencies.search_errors:
            message = (
                "The research search encountered an API error. "
                "No paper could be verified."
            )

        return ResearchResult(
            found=False,
            constraints=constraints,
            explanation=message,
            tool_calls=dependencies.tool_calls
        )

    # Step 6: Verify again before returning.
    from research_tool import matches_constraints

    if not matches_constraints(selected, constraints):
        return ResearchResult(
            found=False,
            constraints=constraints,
            explanation=(
                "The selected paper failed validation."
            ),
            tool_calls=dependencies.tool_calls
        )

    return ResearchResult(
        found=True,
        constraints=constraints,
        paper=selected,
        explanation=decision.explanation,
        tool_calls=dependencies.tool_calls
    )
