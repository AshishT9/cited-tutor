# Cited Tutor

[![ci](https://github.com/AshishT9/cited-tutor/actions/workflows/ci.yml/badge.svg)](https://github.com/AshishT9/cited-tutor/actions/workflows/ci.yml)

A course tutor built with Google's Agent Development Kit (ADK) and Gemini. It answers only
from a teacher's notes, and code checks every sentence against the passage it cites before
the student sees it. If the check fails twice, the tutor refuses.

## How it works

1. An ADK agent searches the notes (BM25, split at headings) through a tool.
2. Gemini drafts an answer and cites a passage id in every sentence.
3. `src/verification/source_checker.py` rejects sentences with no citation, a citation that was never retrieved,
   a number missing from the source, an added negation, or mostly outside material.
4. A rejected draft gets one rewrite with the reasons. A second failure becomes a refusal.

## Run it

Needs [uv](https://docs.astral.sh/uv/) and a key from Google AI Studio.

```bash
uv sync
export GOOGLE_API_KEY=...
uv run uvicorn src.orchestrator:create_app --factory --port 8080
```

Open http://localhost:8080. To use your own course, put Markdown files with `##` headings in a
folder and set `NOTES_PATH`. Set `MODEL_NAME` to pin a Gemini version.

Checks: `uv run ruff check . && uv run mypy src && uv run pytest`

## Results

`uv run python -m evals.offline`, with no API key, on 28 passages, 30 questions and 24 claims
written for this project:

| Search | Recall@1 | Recall@4 | MRR |
|---|---|---|---|
| BM25 | 0.900 | 0.933 | 0.921 |
| Counting shared words | 0.900 | 0.967 | 0.922 |

| Source checker | Result |
|---|---|
| Unsupported claims caught | 9 of 12 |
| Supported claims passed | 10 of 12 |

BM25 did not beat simple word counting on a set this small. The three claims the checker
missed reuse the source's words but reverse the meaning, such as "common words count for more
than rare ones".

`uv run python -m evals.live_gemini` measures the full tutor against real Gemini. It has not been
run yet, so there are no live numbers here.

## Documents

| File | Content |
|---|---|
| [spec.md](spec.md) | What it must do and why |
| [plan.md](plan.md) | Design, decisions, risks and sources |
| [tasks.md](tasks.md) | Work items, each tied to a requirement and test |
| [openapi.yaml](openapi.yaml) | API contract, tested against the app |
| [REPORT.md](REPORT.md) | What was checked and what is open |

## Deploy

1. Create an Artifact Registry repository named `apps` and the Secret Manager secret
   `cited-tutor-google-api-key`.
2. Push a first image, then run `terraform apply` in `infra/app` with `project_id` and `image`.
3. Later releases: `gcloud builds submit --config cloudbuild.yaml`.

Pipeline settings are the `_REGION`, `_REPOSITORY` and `_SERVICE` substitutions. Runtime
settings are in [spec.md](spec.md), section 8. The service is private by default.

## Limits and next steps

- The checker compares words, not meaning. Next: add a Gemini entailment check and measure it
  on the same 24 claims.
- The questions and notes have one author, so scores on other courses will differ.
- Next: embeddings with rank fusion, kept only if they beat the table above.
- There is no sign-in or rate limit. Add both before giving it to a class.

Built with an AI coding assistant (Claude).
