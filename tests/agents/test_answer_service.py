import asyncio

import pytest

from evals.scripted_model import ScriptedLlm
from src.agents.answer_service import AnswerService
from src.agents.tutor_agent import REFUSAL, build_agent
from src.utils.exceptions import UpstreamServiceError
from tests.support import BAD, GOOD, drafting


def ask(index, model):
    service = AnswerService(build_agent(index, model), index, max_attempts=2, max_llm_calls=6)
    return asyncio.run(service.answer("Does it scale to zero?"))


def test_supported_answer_comes_with_its_source(index):
    result = ask(index, drafting(GOOD))
    assert result.grounded and result.attempts == 1
    assert [source.id for source in result.sources] == ["deployment-2"]


def test_unsupported_draft_is_rewritten_with_the_reason(index):
    model = drafting(BAD, GOOD)
    result = ask(index, model)
    assert result.answer == GOOD and result.attempts == 2
    assert "number not in source" in model.seen[-1]


def test_second_failure_becomes_a_refusal(index):
    result = ask(index, drafting(BAD, BAD))
    assert result.answer == REFUSAL and not result.grounded and result.sources == []


def test_refusal_is_passed_through(index):
    assert ask(index, drafting(REFUSAL)).attempts == 1


def test_a_passage_that_was_not_retrieved_cannot_be_cited(index):
    assert ask(index, drafting("Agents use tools [agents-2].")).answer == REFUSAL


def test_a_looping_model_is_stopped(index):
    with pytest.raises(UpstreamServiceError):
        ask(index, ScriptedLlm(calls=[("search_notes", {"query": "x"})] * 50))
