"""Check a drafted answer against the passages it cites.

This is a word-level check. It catches missing or invented citations, numbers that are not in
the source, and sentences mostly made of outside material. It does not understand meaning, so
it can miss a claim that reuses the source's words but reverses them.
"""

import logging
import re
from dataclasses import dataclass

from src.retrieval.text import tokens

logger = logging.getLogger(__name__)
MIN_OVERLAP = 0.5
_CITATION = re.compile(r"\[([\w-]+-\d+)\]")
_NEGATION = re.compile(r"\b(?:no|not|never|cannot|without|\w+n't)\b", re.IGNORECASE)


@dataclass(frozen=True)
class Problem:
    sentence: str
    why: str


def cited_ids(text: str) -> list[str]:
    return list(dict.fromkeys(_CITATION.findall(text)))


def split_sentences(text: str) -> list[str]:
    # Citations written after the full stop belong to the sentence before them.
    text = re.sub(r"([.!?])((?:\s*\[[\w-]+-\d+\])+)", r"\2\1", text.strip())
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text) if tokens(s)]


def _check_claim(claim: str, source: str) -> str | None:
    words, known = set(tokens(claim)), set(tokens(source))
    if {word for word in words if word[0].isdigit()} - known:
        return "number not in source"
    if not words or len(words & known) / len(words) < MIN_OVERLAP:
        return "not supported by the cited passage"
    if _NEGATION.search(claim) and not _NEGATION.search(source):
        return "adds a negation the source does not have"
    return None


def _check_sentence(sentence: str, passages: dict[str, str]) -> str | None:
    cited = cited_ids(sentence)
    if not cited:
        return "no citation"
    if any(passage_id not in passages for passage_id in cited):
        return "cites a passage that was not retrieved"
    source = " ".join(passages[passage_id] for passage_id in cited)
    return _check_claim(_CITATION.sub("", sentence), source)


def find_problems(answer: str, passages: dict[str, str]) -> list[Problem]:
    """Every unsupported sentence. An empty list means the answer may be shown."""
    sentences = split_sentences(answer)
    if not sentences:
        return [Problem("", "empty answer")]
    checked = [(sentence, _check_sentence(sentence, passages)) for sentence in sentences]
    problems = [Problem(sentence, why) for sentence, why in checked if why]
    logger.info("Sources checked", extra={"sentences": len(sentences), "problems": len(problems)})
    return problems
