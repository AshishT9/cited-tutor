# Spec: cited-tutor

**Status:** In Review
**Service type:** agent-service  **Cloud:** gcp
**Owner:** AshishT9  **Created:** 2026-12-31

## Approval

| Role | Name | Decision | Date | Notes |
|---|---|---|---|---|
| Lead | | Pending | | |
| Architect | | Pending | | |

A first prototype was written before this spec. The spec then drove the restructure into the
current code. The owner asked for the code to be published before sign-off, so the approval
above is still open.

## 1. Problem and context

Students ask chatbots about their course and get fluent answers that may not match what was
taught. A teacher needs a tutor that stays inside the course notes, shows where each statement
comes from, and says so when the notes do not cover a question.

## 2. Goals and non-goals

**Goals**
- G-1 Answer only from the teacher's notes.
- G-2 Show the source of every sentence.
- G-3 Refuse rather than guess.

**Non-goals**
- Grading, chat history between questions, or answering from the web.

## 3. Consumers

Students, through the built-in page. Other tools, through `/ask`.

## 4. Functional requirements

### FR-1 Notes
- **Given** a folder of Markdown files, **when** the service starts, **then** each `##` section
  becomes one passage with a stable id such as `agents-2`.
- **When** there are no usable notes, **then** startup fails with a clear message.

### FR-2 Cited answers
- **When** a question is covered, **then** every sentence cites a passage that was retrieved for
  this question, and the response includes those passages.

### FR-3 Source check
A draft is rejected if any sentence:
- has no citation, or cites a passage that was not retrieved;
- contains a number that is not in the cited passage;
- shares fewer than half its words with the cited passage;
- adds a negation the cited passage does not have.

### FR-4 Rewrite, then refuse
- **When** a draft is rejected, **then** the model gets the reasons and one more try.
- **When** that fails too, **then** the student sees a fixed refusal, never the rejected draft.

## 5. API summary

Full contract in `openapi.yaml`.

| Method | Path | Purpose | Success | Errors | FR |
|---|---|---|---|---|---|
| GET | / | Student page | 200 | none | FR-2 |
| POST | /ask | Ask a question | 200 | 422, 502 | FR-2 to FR-4 |
| GET | /health | Liveness | 200 | none | NFR-3 |

A refusal is a normal 200 response with `grounded: false`.

## 6. Data

Passages: id, title, text. Questions are not stored after the answer is sent, and no student
identity is collected.

## 7. Non-functional requirements

- NFR-1 Search: the right passage is in the top 4 for at least 93% of the test questions.
- NFR-2 Checker: no worse than 3 of 12 unsupported claims missed and 2 of 12 good ones blocked.
- NFR-3 Health: `/health` touches no dependency.
- NFR-4 Observability: JSON logs with a correlation id. No question text in logs.
- NFR-5 Cost: at most 2 drafts, and 6 model calls per draft, by default.
- NFR-6 Quality: functions of 80 lines or fewer, a test file per module, coverage of 85% or more.

NFR-1 and NFR-2 were set from the first measured results, to stop them getting worse.

## 8. Configuration and secrets

| Name | Kind | Purpose |
|---|---|---|
| APP_ENV | environment | local, dev, test or prod |
| MODEL_NAME, MAX_LLM_CALLS, MAX_ATTEMPTS | environment | Model and its limits |
| NOTES_PATH, LOG_LEVEL | environment | Notes folder and log detail |
| GOOGLE_API_KEY | secret | Gemini access |

## 9. Dependencies

Gemini: if it is down, `/ask` returns 502.

## 10. Open questions

- Q-1 Is a 9 in 12 catch rate good enough for a class, or is a meaning-based check needed first?
- Q-2 How should students sign in, and what is a fair question limit?

## Change log

| Date | Change |
|---|---|
| 2026-12-31 | First version |
