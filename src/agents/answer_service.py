"""Draft, check, rewrite once, then refuse if the answer is still unsupported."""

import logging

from google.adk.agents import LlmAgent, RunConfig
from google.adk.runners import InMemoryRunner
from google.genai import types

from src.agents.tutor_agent import REFUSAL
from src.retrieval.bm25_index import Bm25Index
from src.schemas.answer_schema import AnswerResponse, Source
from src.tools.search_tool import RETRIEVED_KEY
from src.utils.exceptions import UpstreamServiceError
from src.verification.source_checker import Problem, cited_ids, find_problems

logger = logging.getLogger(__name__)
APP_NAME = "tutor"
USER_ID = "student"


def _rewrite_request(problems: list[Problem]) -> str:
    listed = "\n".join(f"{problem.why}: {problem.sentence}" for problem in problems)
    return (
        "Your draft failed the source check. Rewrite it using only the passages, or refuse.\n"
        + listed
    )


class AnswerService:
    def __init__(
        self, agent: LlmAgent, index: Bm25Index, *, max_attempts: int, max_llm_calls: int
    ) -> None:
        self._runner = InMemoryRunner(agent=agent, app_name=APP_NAME)
        self._index = index
        self._max_attempts = max_attempts
        self._max_llm_calls = max_llm_calls

    async def _draft(self, session_id: str, message: str) -> str:
        draft = ""
        content = types.Content(role="user", parts=[types.Part(text=message)])
        try:
            async for event in self._runner.run_async(
                user_id=USER_ID,
                session_id=session_id,
                new_message=content,
                run_config=RunConfig(max_llm_calls=self._max_llm_calls),
            ):
                if event.is_final_response() and event.content:
                    draft = "".join(part.text or "" for part in event.content.parts or [])
        except Exception as exc:  # any model or framework failure looks the same to a student
            logger.exception("Agent run failed")
            raise UpstreamServiceError("The tutor is unavailable. Please try again.") from exc
        return draft.strip()

    async def _retrieved(self, session_id: str) -> dict[str, str]:
        session = await self._runner.session_service.get_session(
            app_name=APP_NAME, user_id=USER_ID, session_id=session_id
        )
        ids = session.state.get(RETRIEVED_KEY, []) if session else []
        return {i: self._index.by_id[i].full_text for i in ids}

    async def answer(self, question: str) -> AnswerResponse:
        sessions = self._runner.session_service
        session = await sessions.create_session(app_name=APP_NAME, user_id=USER_ID)
        message = question
        try:
            for attempt in range(1, self._max_attempts + 1):
                draft = await self._draft(session.id, message)
                if draft == REFUSAL:
                    logger.info("Tutor refused", extra={"attempt": attempt})
                    return AnswerResponse(answer=REFUSAL, grounded=False, attempts=attempt)
                problems = find_problems(draft, await self._retrieved(session.id))
                if not problems:
                    logger.info("Answer supported", extra={"attempt": attempt})
                    return self._supported(draft, attempt)
                logger.warning("Draft rejected", extra={"attempt": attempt})
                message = _rewrite_request(problems)
        finally:
            await sessions.delete_session(app_name=APP_NAME, user_id=USER_ID, session_id=session.id)
        return AnswerResponse(answer=REFUSAL, grounded=False, attempts=self._max_attempts)

    def _supported(self, draft: str, attempt: int) -> AnswerResponse:
        passages = [self._index.by_id[i] for i in cited_ids(draft)]
        sources = [Source(id=p.id, title=p.title, text=p.text) for p in passages]
        return AnswerResponse(answer=draft, grounded=True, attempts=attempt, sources=sources)

    async def close(self) -> None:
        await self._runner.close()
