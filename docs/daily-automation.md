# Daily LeetCode automation

This document describes the daily solution pipeline in this repository.

## Workflow overview

The GitHub Actions workflow is defined in `.github/workflows/leetcode-daily.yml`.

1. **Prepare the runner** — check out the repository and set up Python 3.12.
2. **Run unit tests** — execute the tests in `scripts/test_*.py` before attempting a new solution.
3. **Find the challenge** — `scripts/daily_challenge_search.py` queries available challenge sources and checks that the returned problem matches the requested India Standard Time date.
4. **Generate a solution** — `scripts/daily_solver.py` asks the configured Gemini model for a Python solution. It can try configured Gemini fallbacks and an optional Groq fallback.
5. **Validate and review** — the solver checks the generated Python structure and imports, then asks the AI reviewer to inspect the algorithm. Rejected solutions receive only the configured number of repair attempts.
6. **Enforce the daily limit** — before writing a solution, the solver checks its saved state and the repository's commit history for a Python solution push on the current Asia/Kolkata calendar day.
7. **Commit only when ready** — the workflow's commit step runs only when the solver reports that a new solution was created.

## Safety rules

- Do not push a problem if the daily challenge's date or identity cannot be verified.
- Do not create a duplicate solution when one already exists.
- Do not exceed one daily Python solution push per Asia/Kolkata calendar day.
- Do not push a generated candidate that failed validation or review.
- Do not bypass a review rejection for an ordinary AI-generated solution.
- The curated LeetCode #3872 fallback is narrowly scoped to that exact problem and must pass its local verification checks.

A failed run should leave the daily solution unchanged. Read the Actions log to find the reason rather than manually changing the daily state file.

## Configuration

The workflow passes these settings to the solver:

| Setting | Purpose |
| --- | --- |
| `GEMINI_API_KEY` | Required Gemini API credential |
| `GEMINI_MODEL` and fallback model variables | Ordered Gemini model choices |
| `GROQ_API_KEY` | Optional secondary provider credential |
| `GROQ_MODEL` | Groq model name |
| `AI_REVIEW_REPAIR_ATTEMPTS` | Maximum repair attempts after a review rejection |
| `GEMINI_RETRY_ROUNDS` | Retry rounds for transient provider failures |

The GitHub Actions workflow supplies `GITHUB_TOKEN` and `GITHUB_REPOSITORY` to the solver. Keep all credentials in GitHub Actions secrets or the platform-provided token context; never hard-code them.

## Local tests

From the repository root, run:

```bash
python -m unittest discover -s scripts -p "test_*.py"
```

Tests mock network calls and provider responses. They are intended to check parsing, source agreement, retry behavior, code validation, review handling, and the daily push safeguards without spending API credits.
