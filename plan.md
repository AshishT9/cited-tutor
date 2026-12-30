# Plan: cited-tutor

Implements `spec.md`.

## 1. Services

| Concern | Choice | Why |
|---|---|---|
| Compute | Cloud Run | Runs one container with no servers to manage |
| Agent framework | Google ADK with Gemini | Tool calling, sessions and call limits are built in |
| Config | Environment variables set at deploy | Few settings; a config store would add a call at startup |
| Secrets | Secret Manager, exposed as environment variables | No secret in the image or repository |
| Logs | JSON on stdout to Cloud Logging | No agent or library needed |
| Infrastructure | Terraform in `infra/app` | Repeatable |
| CI | GitHub Actions | Results are public beside the code |
| Deploy | Cloud Build, `cloudbuild.yaml` | Runs inside the project with its own identity |
| Search | In-memory BM25 | A course fits in memory; no service or key needed |

## 2. Architecture

```mermaid
flowchart LR
  S[Student] --> Ask["/ask"] --> Answer[Answer service]
  Answer --> Agent[ADK agent and Gemini]
  Agent -->|search_notes| Index[(BM25 index)]
  Agent -->|draft| Check{Source check}
  Check -->|supported| S
  Check -->|first failure: reasons| Agent
  Check -->|second failure| Refuse[Refusal] --> S
```

## 3. Layout

```
evals/claims.json
evals/live_gemini.py
evals/offline.py
evals/retrieval.json
evals/scripted_model.py
infra/app/main.tf
infra/app/variables.tf
src/agents/answer_service.py
src/agents/tutor_agent.py
src/config/config.py
src/orchestrator.py
src/retrieval/bm25_index.py
src/retrieval/notes_loader.py
src/retrieval/text.py
src/routers/health.py
src/routers/page.py
src/routers/questions.py
src/schemas/answer_schema.py
src/schemas/error_schema.py
src/static/page.html
src/tools/search_tool.py
src/utils/exceptions.py
src/utils/logging.py
src/utils/middleware.py
src/verification/source_checker.py
```

`tests/` mirrors `src/`. The course notes are in `notes/`.

## 4. Module responsibilities

| Module | Owns | Must not |
|---|---|---|
| `orchestrator.py` | Building the app | Hold endpoint logic |
| `routers/` | HTTP in and out | Touch the index or the model |
| `agents/tutor_agent.py` | Instruction, model, tool | Judge its own answer |
| `agents/answer_service.py` | Draft, check, rewrite, refuse | Hold checking rules |
| `tools/` | Searching, and recording what was retrieved | Decide what is supported |
| `retrieval/` | Loading, word forms, BM25 | Call the model |
| `verification/` | The source check, as a pure function | Call the model |
| `config/` | Reading the environment | Be bypassed |

## 5. Request flow

`POST /ask`: open a session, let the agent search and draft, collect the passages it retrieved,
check each sentence, return or ask for one rewrite, then delete the session.

## 6. Key decisions

| Decision | Reason |
|---|---|
| Check answers in code, outside the model | A model cannot approve its own invention |
| Only passages retrieved in this session can be cited | Invented or remembered ids fail |
| Refuse after two tries | Bounded cost, and no unsupported text reaches a student |
| Start with BM25, not embeddings | Measurable at once; embeddings must beat it first |

## 7. Error model

| Error | Status | When |
|---|---|---|
| UpstreamServiceError | 502 | Gemini failed or the call limit was reached |
| ConfigError | startup | A setting or the notes are unusable |

## 8. Tests

Unit tests per module, `openapi.yaml` compared with the app, architecture rules in
`tests/test_layering.py`, and `evals/offline.py` with a floor in `tests/test_quality_floor.py`.
`evals/live_gemini.py` needs a key and runs by hand.

## 9. Risks

| Risk | Mitigation |
|---|---|
| The checker compares words, so a reversed meaning can pass | Documented; next step is a Gemini entailment check on the same 24 claims |
| Test questions and notes share an author | Treat scores as a floor for this set only |
| No sign-in or rate limit | The service is private by default (spec Q-2) |
| `gemini-flash-latest` can change behaviour | Pin `MODEL_NAME`; rerun the live eval |

## 10. Dependencies

| Package | Version | Group |
|---|---|---|
| google-adk | 2.17.1 | runtime |
| fastapi | 0.170.8 | runtime |
| pydantic | 2.14.4 | runtime |
| uvicorn | 0.58.0 | runtime |
| httpx, mypy, pytest, pytest-cov, pyyaml, ruff, types-pyyaml | see `pyproject.toml` | dev |

`uv.lock` pins everything else.

## 11. Official documentation consulted

| URL | Decision it informed | Retrieved |
|---|---|---|
| https://docs.cloud.google.com/run/docs/container-contract | Listen on 0.0.0.0 at `PORT`, 8080 by default | 2026-12-31 |
| https://docs.cloud.google.com/run/docs/configuring/services/secrets | Expose Secret Manager secrets as environment variables | 2026-12-31 |
| https://docs.cloud.google.com/run/docs/samples/cloudrun-connect-cloud-sql-parent-tag | `secret_key_ref` in Terraform | 2026-12-31 |
| https://cloud.google.com/run/docs/samples/cloudrun-service-configuration-min-instances | Minimum instances in Terraform | 2026-12-31 |
| https://adk.dev/agents/models/google-gemini/ | `gemini-flash-latest` as the default model | 2026-12-31 |
| https://pypi.org | Package versions | 2026-12-31 |

These were read as search extracts, not full pages.

## 12. Deviations from the team standard

| Deviation | Reason |
|---|---|
| Code published before approval | Owner's request on 2026-12-31 |
| No `config_reader.py` or Parameter Manager | Few settings; see section 1 |
| Repository name has no cloud suffix | Repository already existed |
| No CORS setup | The page and API share one origin |
| Quality gate script is not in CI | It is not part of this repository; `tests/test_layering.py` covers its main rules |
