# Tasks: cited-tutor

| Done | Task | Covers | Test |
|---|---|---|---|
| [x] | T-1 Project files and lockfile | NFR-6 | CI install |
| [x] | T-2 Validated settings | FR-1 | `config/test_config.py` |
| [x] | T-3 JSON logs, correlation ids, errors | NFR-4 | `utils/` |
| [x] | T-4 Health endpoint | NFR-3 | `routers/test_health.py` |
| [x] | T-5 Notes loader | FR-1 | `retrieval/test_notes_loader.py` |
| [x] | T-6 BM25 search | NFR-1 | `retrieval/test_bm25_index.py`, `test_quality_floor.py` |
| [x] | T-7 Source checker | FR-3, NFR-2 | `verification/`, `test_quality_floor.py` |
| [x] | T-8 Search tool and agent | FR-2 | `tools/`, `agents/test_tutor_agent.py` |
| [x] | T-9 Answer service | FR-2, FR-4, NFR-5 | `agents/test_answer_service.py` |
| [x] | T-10 Routers, page and contract | FR-2 | `routers/`, `test_openapi_contract.py` |
| [x] | T-11 Dockerfile, Terraform, pipelines | | See `REPORT.md` for what was run |
| [ ] | T-12 Run the live Gemini eval and record results | G-1 to G-3 | `evals/live_gemini.py` |
| [ ] | T-13 Meaning-based check, compared on the same claims | NFR-2 | `evals/offline.py` |
| [ ] | T-14 Deploy to Cloud Run | | Health check on the live URL |
| [ ] | T-15 Lead or architect approval | | `spec.md` |
