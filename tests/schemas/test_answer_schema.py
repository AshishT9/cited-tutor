import pytest
from pydantic import ValidationError

from src.schemas.answer_schema import QuestionRequest


@pytest.mark.parametrize("question", ["", "hi", "x" * 501])
def test_question_length_is_limited(question):
    with pytest.raises(ValidationError):
        QuestionRequest(question=question)
