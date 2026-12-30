import pytest

from src.verification.source_checker import find_problems

PASSAGES = {"a-1": "Cloud Run runs containers and scales to 10 instances."}


@pytest.mark.parametrize(
    ("answer", "why"),
    [
        ("Cloud Run runs containers.", "no citation"),
        ("Cloud Run runs containers [a-9].", "not retrieved"),
        ("Cloud Run scales to 20 instances [a-1].", "number"),
        ("Paris is the French capital [a-1].", "not supported"),
        ("Cloud Run never runs containers [a-1].", "negation"),
        ("Cloud Run runs containers [a-1]. It is the best.", "no citation"),
        ("", "empty"),
        ("[a-1]", "not supported"),
    ],
)
def test_unsupported_answers_are_caught(answer, why):
    assert why in find_problems(answer, PASSAGES)[0].why


@pytest.mark.parametrize(
    "answer", ["Cloud Run runs containers [a-1].", "It runs containers. [a-1]"]
)
def test_supported_answers_pass(answer):
    assert find_problems(answer, PASSAGES) == []
