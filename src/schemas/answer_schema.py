"""Question and answer shapes."""

from pydantic import BaseModel, Field


class QuestionRequest(BaseModel):
    question: str = Field(min_length=3, max_length=500)


class Source(BaseModel):
    id: str
    title: str
    text: str


class AnswerResponse(BaseModel):
    answer: str
    grounded: bool
    attempts: int
    sources: list[Source] = Field(default_factory=list)
