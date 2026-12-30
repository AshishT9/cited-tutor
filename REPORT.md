# Implementation Report: cited-tutor

**Date:** 2026-12-31  **Spec status:** In Review, not yet approved

## 1. Summary

A course tutor on Google ADK. It drafts answers from retrieved notes, checks every sentence in
code, asks for one rewrite, and otherwise refuses.

## 2. Requirement traceability

Paths are under `src/` and `tests/`.

| Requirement | Implemented in | Tested by |
|---|---|---|
| FR-1 Notes | `retrieval/notes_loader.py` | `retrieval/test_notes_loader.py` |
| FR-2 Cited answers | `agents/`, `tools/search_tool.py` | `agents/test_answer_service.py` |
| FR-3 Source check | `verification/source_checker.py` | `verification/test_source_checker.py` |
| FR-4 Rewrite, then refuse | `agents/answer_service.py` | `agents/test_answer_service.py` |
| NFR-1, NFR-2 Quality floors | `retrieval/`, `verification/` | `test_quality_floor.py` |
| NFR-3 to NFR-6 | `routers/health.py`, `utils/`, `config/` | `routers/test_health.py`, `utils/`, `test_layering.py` |

## 3. Results

Run from a fresh clone on 2026-12-31, Python 3.12.

| Check | Result |
|---|---|
| ruff lint and format | Clean |
| mypy strict | Clean, 26 files |
| pytest | 48 passed, 99% coverage |
| Search, right passage in top 4 | 28 of 30 |
| Unsupported claims caught | 9 of 12 |
| Supported claims passed | 10 of 12 |
| Service starts and `/health` answers | Yes |
| Team quality gate | 1 error: the spec is not approved. No warnings |

## 4. Not verified

- **Real Gemini:** not called. Tests drive the real ADK runner with a scripted model.
- **Container image:** built and started by the CI workflow; see its latest run for the result.
- **Terraform and Cloud Build:** the files parse, but nothing has been planned, applied or run.
- **Live deployment:** none.

## 5. Deviations

See `plan.md`, section 12.

## 6. Open items

- Lead or architect approval of `spec.md`.
- Run `evals/live_gemini.py` and record the results.
- Deploy to Cloud Run.
- Add a meaning-based check for the 3 claims the word check misses.
- Add sign-in and a rate limit before giving it to a class.
