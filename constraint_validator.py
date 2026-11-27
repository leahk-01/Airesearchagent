import re

from models import ResearchConstraints


def validate_citation_constraints(
    request: str,
    constraints: ResearchConstraints
) -> ResearchConstraints:

    request = request.lower()

    rules = [
        (r"at least\s+([\d,]+)\s+citations?", "min", 0),
        (r"more than\s+([\d,]+)\s+citations?", "min", 1),
        (r"over\s+([\d,]+)\s+citations?", "min", 1),
        (r"at most\s+([\d,]+)\s+citations?", "max", 0),
        (r"fewer than\s+([\d,]+)\s+citations?", "max", -1),
        (r"less than\s+([\d,]+)\s+citations?", "max", -1),
        (r"under\s+([\d,]+)\s+citations?", "max", -1),
        (r"approximately\s+([\d,]+)\s+citations?", "approx", 0),
        (r"around\s+([\d,]+)\s+citations?", "approx", 0)
    ]

    for pattern, operator, adjustment in rules:

        match = re.search(pattern, request)

        if match:
            count = int(match.group(1).replace(",", ""))
            corrected_count = count + adjustment

            if (
                constraints.citation_operator != operator
                or constraints.citation_count != corrected_count
            ):
                print(
                    "[VALIDATION] Correcting citation constraint:"
                )

                print(
                    f"Original: "
                    f"{constraints.citation_operator} "
                    f"{constraints.citation_count}"
                )

                print(
                    f"Corrected: {operator} {corrected_count}"
                )

            constraints.citation_operator = operator
            constraints.citation_count = corrected_count

            break

    return constraints