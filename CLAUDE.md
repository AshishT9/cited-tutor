# CLAUDE.md: cited-tutor

## Workflow
Change `spec.md` or `plan.md` first for any behaviour change, get approval, update `tasks.md`,
then code. Record deviations in `plan.md`.

## Rules
- No answer reaches a student without passing `src/verification/source_checker.py`.
- Do not lower the floors in `tests/test_quality_floor.py` or edit test data to pass them.
- Only `src/config/config.py` reads the environment.
- Routers call services, never the index or the model.
- Pin packages with `==` and run `uv lock`.
- Log outcomes with module loggers. Never log secrets, or question text.
- Turn I/O failures into a domain error from `src/utils/exceptions.py`.
- Functions stay within 80 lines, and every module has `tests/.../test_<module>.py`.
- `/health` touches nothing. The port is 8080 everywhere.

## Commands
- `uv sync`
- `uv run ruff check . && uv run ruff format --check . && uv run mypy src`
- `uv run pytest --cov=src`
- `uv run python -m evals.offline`
- `uv run python -m scripts.export_openapi` after an API change
