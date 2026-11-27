# Research Scout — AI Research Agent

## Project Overview

Research Scout is an AI research assistant built using PydanticAI, Google Gemini and the OpenAlex API. The agent accepts natural-language research requests, extracts publication-year and citation constraints, searches for academic papers and returns an evidence-based recommendation.

The application combines LLM reasoning with deterministic validation to ensure that recommended papers satisfy the validated constraints and that citation counts originate from an external source rather than the LLM.

## 1. Setup and Installation

### Prerequisites

- Python 3.11 or later
- Google Gemini API key
- OpenAlex API key

Clone the repository and navigate to the project directory.

Create a virtual environment:

```powershell
python -m venv .venv
```

Activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Install Dependencies

```powershell
python -m pip install -r requirements.txt
```

The main dependencies are:

- PydanticAI
- Pydantic
- HTTPX
- Python-dotenv
- Pytest

## 2. API Configuration

Create a `.env` file in the root directory and add the following environment variables:

```dotenv
GOOGLE_API_KEY=your_google_api_key
OPENALEX_API_KEY=your_openalex_api_key
LLM_MODEL=google:gemini-3.5-flash-lite
```

API keys can be obtained from:

- Google AI Studio: https://aistudio.google.com/
- OpenAlex: https://openalex.org/

Google Gemini was selected because it supports tool calling and structured outputs through PydanticAI.

Initially, Gemini 2.5 Flash was selected, but it returned an HTTP 404 error because the model was no longer available to new users of the API. Gemini 3.8 Flash was subsequently used, and the final evaluation used Gemini 3.5 Flash Lite.

The Gemini API applies usage restrictions based on requests per minute, tokens per minute and daily quotas. Current limits can be checked through Google AI Studio.

The `.env` file is excluded from Git using `.gitignore` to prevent API credentials from being exposed.

## 3. Running the Agent

Start the application:

```powershell
python main.py
```

Enter a research request, for example:

> Find a research paper about retrieval-augmented generation published before 2021 with more than 500 citations.

The agent returns a structured response containing the paper title, authors, publication year, citation count, citation source, paper URL and an explanation of its relevance.

If no suitable paper can be verified, the agent returns a no-match response.

Enter `exit` to terminate the application.

### Agent Workflow

1. The parser agent extracts research constraints from the user's request.
2. A deterministic validator checks and corrects explicit citation requirements.
3. The research agent generates a search query and calls the OpenAlex tool.
4. Retrieved papers are filtered according to the year and citation constraints.
5. The LLM assesses relevance and selects a suitable paper.
6. The application verifies the selected paper against the retrieved metadata before returning the final response.

The LLM handles natural-language understanding, search-query generation and relevance assessment, while Python handles numerical validation, metadata verification and execution limits.

## 4. Evaluation

### Evaluation Methodology

The evaluation combines deterministic unit testing, automated agent evaluation and manual assessment of recommendation quality.

The following criteria are considered:

- Relevance of the selected paper.
- Compliance with publication-year constraints.
- Compliance with citation-count constraints.
- Validity of citation sources.
- Absence of hallucinated information.
- Usefulness of the explanation.
- Tool-call frequency and workflow completion.

### Unit Testing

The deterministic filtering logic was tested independently of the LLM and OpenAlex API.

The tests cover valid and invalid publication years, minimum and maximum citation requirements, exact-year constraints and approximate citation counts.

Run the unit tests:

```powershell
python -m pytest -v
```

All implemented unit tests passed during development.

### Evaluation Dataset

Ten research prompts were created to test different combinations of constraints, including broad and narrow topics, ambiguous requests and cases where no suitable paper should be found.

| Test | Research topic | Year constraint | Citation constraint |
|---|---|---|---|
| 1 | Retrieval-augmented generation | Before 2021 | More than 500 |
| 2 | LLM agents for software engineering | After 2022 | At least 100 |
| 3 | Transformer neural networks | 2017 | At least 1,000 |
| 4 | Diffusion models | After 2021 | More than 100 |
| 5 | Reinforcement learning | Before 2019 | None |
| 6 | Autonomous AI agents using tools | None | None |
| 7 | Machine learning | 2024 | Fewer than 100 |
| 8 | Quantum machine learning | 2027 | At least 1,000,000 |
| 9 | Graph neural networks | 2022 | Approximately 500 |
| 10 | AI in software development | None | None |

Test 8 represents an expected no-match scenario, while test 10 represents an ambiguous research request.

Run the evaluation:

```powershell
python evaluate.py
```

The evaluation results are exported as CSV files in the `results/` directory.

### First Evaluation — Baseline

During the initial evaluation, five out of ten research workflows completed successfully.

Eight prompts completed the constraint extraction stage, of which seven contained correctly extracted numerical constraints. This corresponds to an accuracy of 87.5% among completed parsing stages.

However, the evaluation script reported an accuracy of 50% because its exception handling incorrectly classified successfully extracted constraints as incorrect when subsequent research execution failed.

Another issue was identified in test 7, where the LLM interpreted fewer than 100 citations as a minimum of 99 citations rather than a maximum of 99.

The five completed research workflows each required one research tool call.

### Second Evaluation — Repeated Baseline

The same ten prompts were evaluated again without making changes to the implementation.

The second evaluation produced worse results, with only three completed research workflows.

Seven prompts completed constraint extraction, of which five were correct, resulting in an accuracy of approximately 71.4% among completed parsing stages.

The evaluator reported an accuracy of 30% due to the previously identified error-handling issue.

The second evaluation revealed several problems:

- HTTP 429 errors caused by Gemini API rate limits.
- Incorrect interpretation of minimum and maximum citation constraints.
- Excessive research tool invocations.
- Loss of evaluation information when exceptions occurred.

For example, test 4 attempted six tool invocations despite the intended limit of three external searches.

This demonstrated that the agent could produce inconsistent results when processing identical inputs and that additional safeguards were necessary.

### Implemented Improvements

**1. Request throttling**

A 45-second delay was introduced between evaluation prompts to reduce the frequency of API requests and address the observed rate-limit interruptions.

**2. Deterministic citation constraint validation**

A regular-expression-based validator was implemented to identify explicit numerical citation requirements in the original user request and correct incorrectly extracted comparison operators.

For example:

| User requirement | Incorrect LLM output | Corrected output |
|---|---|---|
| Fewer than 100 citations | Minimum 99 | Maximum 99 |
| More than 100 citations | Maximum 100 | Minimum 101 |

The parser agent's instructions were also updated with clearer citation comparison rules and examples.

**3. Improved tool-call management**

The research agent's instructions were updated with clearer stopping conditions.

PydanticAI usage limits were introduced to restrict each research-agent execution to six model requests and three tool calls.

**4. Improved evaluation error handling**

The exception-handling implementation was modified to preserve extracted constraints, tool-call counts and execution errors when the research stage fails.

This allows constraint extraction accuracy to be evaluated separately from overall workflow completion.

### Third Evaluation — Targeted Evaluation After Improvements

Following the implemented changes, tests 6–10 were evaluated again.

All five research workflows completed successfully without observed HTTP 429 interruptions.

The final extracted numerical constraints were correct for all five prompts.

| Test | Constraints correct | Tool calls | Matching candidates per search | Completed |
|---|---|---:|---|---|
| 6 | Yes | 1 | 50 | Yes |
| 7 | Yes, after correction | 2 | 30, 1 | Yes |
| 8 | Yes | 3 | 0, 0, 0 | Yes |
| 9 | Yes | 2 | 0, 2 | Yes |
| 10 | Yes | 1 | 50 | Yes |

Test 7 demonstrated that the deterministic validation layer successfully corrected an incorrect citation operator before the research agent executed.

Test 8 returned no matching candidates across three searches, demonstrating appropriate filtering under restrictive requirements.

Test 9 demonstrated adaptive search behavior, as the agent reformulated its initial unsuccessful query and retrieved two eligible candidates.

The agent performed nine tool calls across the five requests, resulting in an average of 1.8 tool calls per request.

### Fourth Evaluation — Final Full Evaluation

Following the successful targeted evaluation, all ten prompts were evaluated again using the improved implementation.

Nine out of ten research workflows completed successfully, resulting in a workflow completion rate of 90%.

All nine completed parsing stages produced correct final numerical constraints after deterministic validation.

The evaluation script reported an overall constraint extraction accuracy of 90%, including the unsuccessful parsing stage.

| Test | Final constraints correct | Tool calls | Matching candidates per search | Execution status |
|---|---|---:|---|---|
| 1 | Yes | 1 | 2 | Completed |
| 2 | Yes | 1 | 10 | Completed |
| 3 | Not evaluated | 0 | N/A | HTTP 503 |
| 4 | Yes, after correction | 1 | 41 | Completed |
| 5 | Yes | 1 | 40 | Completed |
| 6 | Yes | 1 | 50 | Completed |
| 7 | Yes, after correction | 2 | 30, 1 | Completed |
| 8 | Yes | 3 | 0, 0, 0 | Completed |
| 9 | Yes | 2 | 0, 3 | Completed |
| 10 | Yes | 1 | 50 | Completed |

#### Effectiveness of Deterministic Validation

During the final evaluation, the LLM still produced incorrect citation operators in tests 4 and 7.

In test 4, the request specified more than 100 citations, but the LLM returned a maximum of 100 citations. The validator corrected this to a minimum of 101 citations.

In test 7, the request specified fewer than 100 citations, but the LLM returned a minimum of 100 citations. The validator corrected this to a maximum of 99 citations.

Both errors were corrected before the research agent executed.

| Metric | Result |
|---|---:|
| Completed parsing stages | 9 |
| Correct raw LLM constraints | 7 |
| Incorrect raw LLM constraints | 2 |
| Raw LLM constraint accuracy | 77.8% |
| Correct constraints after validation | 9 |
| Constraint accuracy after validation | 100% |

This demonstrates that the deterministic validator improved the reliability of the application even though the LLM continued making constraint interpretation errors.

#### API Availability

No HTTP 429 rate-limit errors occurred during the final evaluation.

However, test 3 failed during constraint extraction because the Gemini API returned an HTTP 503 Service Unavailable error, indicating that the model was experiencing high demand.

Unlike the previous HTTP 429 errors, this failure was related to temporary model availability rather than exceeding the observed request limits.

This remains a limitation of relying on an external LLM provider. Automatic retries could improve the application's ability to recover from such failures.

#### Tool Usage

The final evaluation recorded a total of 13 research tool calls.

This corresponds to an average of 1.3 calls across all ten evaluation prompts, or approximately 1.44 calls per completed workflow.

No request exceeded the configured limit of three research tool calls.

Test 8 required three searches, all of which returned zero matching candidates. Test 9 required two searches after its initial query returned no results.

### Evaluation Comparison

| Metric | Evaluation 1 | Evaluation 2 | Evaluation 3 | Evaluation 4 |
|---|---:|---:|---:|---:|
| Prompts evaluated | 10 | 10 | 5 | 10 |
| Completed workflows | 5 | 3 | 5 | 9 |
| Workflow completion rate | 50% | 30% | 100% | 90% |
| Completed parsing stages | 8 | 7 | 5 | 9 |
| Correct raw LLM constraints | 7 | 5 | 4 | 7 |
| Correct final constraints | 7 | 5 | 5 | 9 |
| Final constraint accuracy among completed parses | 87.5% | 71.4% | 100% | 100% |
| Raw LLM constraint errors | 1 | 2 | 1 | 2 |
| Uncorrected constraint errors | 1 | 2 | 0 | 0 |
| Observed tool invocations | 5 | 10 | 9 | 13 |

The final evaluation demonstrates an improvement in workflow completion compared with the initial baseline evaluations.

Workflow completion increased from 50% in the first evaluation and 30% in the second evaluation to 90% in the final full evaluation.

The implemented validation layer also prevented the observed citation interpretation errors from reaching the research agent.

The 45-second delay appeared effective in addressing the previous rate-limit interruptions, while the introduction of usage limits controlled excessive tool invocations.

However, the third evaluation used only five targeted prompts, and the final evaluation used a different Gemini model. Therefore, the evaluations demonstrate improved application behavior but do not isolate the individual effect of each modification.

### Manual Recommendation Assessment

The CSV results were reviewed to assess the relevance of the recommended papers, compliance with the research constraints and the usefulness of the generated explanations.

The returned recommendations appeared relevant to the requested research topics, and the automated validation confirmed compliance with the extracted numerical constraints.

Test 8 returned no matching candidates, which was the expected behavior given its unrealistic citation and publication-year requirements.

No obvious factual hallucinations were identified during the review of the returned recommendations. However, the generated explanations were not independently verified against the full research papers.

Test 3 could not be assessed during the final evaluation because of the HTTP 503 error returned by the Gemini API.

## 5. Reflection

### What worked well?

The integration between PydanticAI and OpenAlex successfully enabled the agent to retrieve real academic research metadata.

Structured outputs and deterministic filtering provided a consistent way of processing and validating research constraints.

The agent also demonstrated adaptive behavior by reformulating unsuccessful search queries.

The deterministic citation validator was particularly effective. During the final evaluation, it corrected two incorrect LLM outputs, improving numerical constraint accuracy from 77.8% to 100% among completed parsing stages.

### What failed or was unreliable?

The initial evaluations revealed inconsistent constraint extraction, API rate-limit interruptions and excessive tool invocations.

Despite receiving explicit instructions, the LLM occasionally reversed minimum and maximum citation operators.

The original evaluation implementation also produced misleading metrics by discarding previously collected information when exceptions occurred.

These problems were addressed through deterministic constraint correction, request throttling, bounded execution and improved error handling.

The final evaluation completed nine out of ten workflows. The remaining failure was caused by an HTTP 503 error from the Gemini API due to high model demand.

This demonstrated that external service availability remains a limitation even when the application's own logic works correctly.

### How often did the agent need tool calls?

The five completed workflows in the first evaluation required one research tool call each.

During the second evaluation, one request attempted six tool invocations, demonstrating the need for stronger execution limits.

Following the improvements, the targeted evaluation required nine research tool calls across five requests.

The final full evaluation required 13 research tool calls across ten prompts, averaging 1.3 calls per request.

No request exceeded the configured three-call budget during either improved evaluation.

### Did the LLM hallucinate?

No obvious factual hallucinations were identified during the review of the evaluation results.

The LLM occasionally interpreted minimum and maximum citation requirements incorrectly.

These errors were classified as semantic constraint interpretation errors rather than factual hallucinations because the LLM misunderstood the user's requirements instead of inventing research information.

To prevent fabricated research metadata, publication years, authors, citation counts and source URLs are retrieved directly from OpenAlex.


### How were incorrect answers prevented?

The application uses structured Pydantic models, deterministic citation correction, publication-year and citation filtering, external research metadata and verification of selected paper identifiers.

The deterministic validation layer corrected the observed citation interpretation errors before the research tool executed.

The final paper identifier is also checked against previously retrieved papers to prevent the agent from returning an invented paper identifier as a verified recommendation.

These safeguards reduce the risk of incorrect answers by combining LLM reasoning with deterministic application logic.

### What would be improved with more time?

- Implement automatic retries with exponential backoff to handle HTTP 429 and HTTP 503 errors.
- Apply filtering directly through the OpenAlex API and support pagination.
- Extend deterministic validation to more complex research constraints.
- Improve verification of LLM-generated explanations.
- Conduct additional evaluations using a larger dataset and consistent model configuration.
- Measure execution time, token consumption and operational costs.

Overall, the assignment demonstrated that reliable AI agents require more than prompt engineering. Combining LLM reasoning with deterministic software logic, external evidence and systematic evaluation improves application reliability.
