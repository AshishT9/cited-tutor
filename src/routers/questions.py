"""Ask the tutor a question."""

from typing import Annotated, cast

from fastapi import APIRouter, Depends, Request

from src.agents.answer_service import AnswerService
from src.schemas.answer_schema import AnswerResponse, QuestionRequest
from src.schemas.error_schema import ErrorResponse

router = APIRouter(tags=["questions"])


def _answer_service(request: Request) -> AnswerService:
    return cast(AnswerService, request.app.state.answer_service)


@router.post("/ask", responses={502: {"model": ErrorResponse}})
async def ask(
    body: QuestionRequest, service: Annotated[AnswerService, Depends(_answer_service)]
) -> AnswerResponse:
    return await service.answer(body.question)
