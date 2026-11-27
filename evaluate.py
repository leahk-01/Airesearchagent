import asyncio
import csv
import json
import os

from agent import run_research
from research_tool import matches_constraints


async def evaluate():

    with open(
        "evaluation_prompts.json",
        encoding="utf-8"
    ) as file:
        test_cases = json.load(file)
      #  test_cases = [
       #     case for case in test_cases
       #    if case["id"] in [6, 7,8,9,10]
       # ]

    os.makedirs("results", exist_ok=True)

    records = []

    for case in test_cases:
        print(f"\nRunning test {case['id']}...")

        if case["id"] != 1:
            await asyncio.sleep(45)

        try:
            result = await run_research(case["prompt"])

            constraints = result.constraints

            extraction_correct = (
                constraints.year_operator ==
                case["expected_year_operator"]
                and constraints.year == case["expected_year"]
                and constraints.citation_operator ==
                case["expected_citation_operator"]
                and constraints.citation_count ==
                case["expected_citation_count"]
            )

            paper_valid = (
                result.paper is not None
                and matches_constraints(
                    result.paper, constraints
                )
            )

            evidence_valid = (
                result.paper is not None
                and bool(result.paper.citation_source)
                and bool(result.paper.url)
            )

            expected_found = case["expected_found"]

            outcome_correct = (
                    result.execution_error is None
                    and (
                            expected_found is None
                            or result.found == expected_found
                    )
            )
            records.append({
                "test_id": case["id"],
                "prompt": case["prompt"],
                "found": result.found,
                "extraction_correct": extraction_correct,
                "paper_valid": paper_valid,
                "evidence_valid": evidence_valid,
                "outcome_correct": outcome_correct,
                "tool_calls": result.tool_calls,
                "paper_title": (
                    result.paper.title if result.paper else ""
                ),
                "publication_year": (
                    result.paper.publication_year
                    if result.paper else ""
                ),

                "citation_count": (
                    result.paper.citation_count
                    if result.paper else ""
                ),

                "citation_source": (
                    result.paper.citation_source
                    if result.paper else ""
                ),

                "paper_url": (
                    result.paper.url
                    if result.paper else ""
                ),

                "abstract": (
                    result.paper.abstract
                    if result.paper else ""
                ),
                "explanation": result.explanation,
                "error": result.execution_error or ""
            })

        except Exception as exc:
            print(
                f"[ERROR] Test {case['id']}: "
                f"{type(exc).__name__}: {exc}",
                flush=True
            )
            records.append({
                "test_id": case["id"],
                "prompt": case["prompt"],
                "found": False,
                "extraction_correct": False,
                "paper_valid": False,
                "evidence_valid": False,
                "outcome_correct": False,
                "tool_calls": 0,
                "paper_title": "",
                "publication_year": "",
                "citation_count": "",
                "citation_source": "",
                "paper_url": "",
                "abstract": "",
                "explanation": "",
                "error": str(exc)
            })

    output_file = "results/evaluation_results.csv"

    with open(
        output_file,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=records[0].keys()
        )

        writer.writeheader()
        writer.writerows(records)

    total = len(records)

    extraction_passed = sum(
        record["extraction_correct"]
        for record in records
    )

    print("\n=== EVALUATION SUMMARY ===")
    print(f"Tests run: {total}")
    print(
        f"Constraint extraction accuracy: "
        f"{extraction_passed / total:.0%}"
    )

    print(
        "Total research tool calls:",
        sum(r["tool_calls"] for r in records)
    )

    print("Results saved to:", output_file)


if __name__ == "__main__":
    asyncio.run(evaluate())
