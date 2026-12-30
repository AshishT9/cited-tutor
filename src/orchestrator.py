"""Build the app: settings, logging, index, agent, middleware and routes."""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from google.adk.models import BaseLlm

from src.agents.answer_service import AnswerService
from src.agents.tutor_agent import build_agent
from src.config.config import Settings, get_settings
from src.retrieval.bm25_index import Bm25Index
from src.retrieval.notes_loader import load_notes
from src.routers import health, page, questions
from src.utils.exceptions import ServiceError, service_error_handler
from src.utils.logging import configure_logging
from src.utils.middleware import CorrelationIdMiddleware

logger = logging.getLogger(__name__)


def create_app(settings: Settings | None = None, model: BaseLlm | None = None) -> FastAPI:
    settings = settings or get_settings()
    configure_logging(settings.service_name, settings.app_env, settings.log_level)
    index = Bm25Index(load_notes(settings.notes_path))
    service = AnswerService(
        build_agent(index, model or settings.model_name),
        index,
        max_attempts=settings.max_attempts,
        max_llm_calls=settings.max_llm_calls,
    )

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        yield
        await service.close()

    app = FastAPI(title="Cited Tutor", version="0.1.0", lifespan=lifespan)
    app.state.answer_service = service
    app.add_middleware(CorrelationIdMiddleware)
    app.add_exception_handler(ServiceError, service_error_handler)
    for router in (health.router, page.router, questions.router):
        app.include_router(router)
    logger.info("Application ready")
    return app
