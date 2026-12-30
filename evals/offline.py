"""Measure search and the source checker on labelled data. No API key needed."""

import json
from pathlib import Path

from src.retrieval.bm25_index import Bm25Index
from src.retrieval.notes_loader import load_notes
from src.retrieval.text import tokens
from src.verification.source_checker import find_problems

ROOT = Path(__file__).resolve().parent.parent


def overlap_search(index: Bm25Index, query: str) -> list[str]:
    """Baseline: rank by how many query words a passage shares."""
    q = set(tokens(query))
    ranked = sorted(
        index.passages, key=lambda c: (-len(q & set(tokens(c.title + " " + c.text))), c.id)
    )
    return [c.id for c in ranked]


def retrieval_scores(rank) -> dict:
    cases = json.loads((ROOT / "evals/retrieval.json").read_text())
    ranks = []
    for question, expected in cases:
        ids = rank(question)
        ranks.append(ids.index(expected) + 1 if expected in ids else None)
    n = len(ranks)
    return {
        "questions": n,
        "recall@1": round(sum(r == 1 for r in ranks) / n, 3),
        "recall@4": round(sum(bool(r and r <= 4) for r in ranks) / n, 3),
        "mrr": round(sum(1 / r for r in ranks if r) / n, 3),
    }


def checker_scores(index: Bm25Index) -> dict:
    cases = json.loads((ROOT / "evals/claims.json").read_text())
    missed, blocked = [], []
    for claim, ids, supported in cases:
        passages = {i: index.by_id[i].full_text for i in ids}
        passed = not find_problems(claim, passages)
        if passed and not supported:
            missed.append(claim)
        if supported and not passed:
            blocked.append(claim)
    bad = sum(not c[2] for c in cases)
    return {
        "unsupported_caught": f"{bad - len(missed)}/{bad}",
        "supported_passed": f"{len(cases) - bad - len(blocked)}/{len(cases) - bad}",
        "missed": missed,
        "wrongly_blocked": blocked,
    }


def run() -> dict:
    index = Bm25Index(load_notes(ROOT / "notes"))
    everything = len(index.passages)
    return {
        "bm25": retrieval_scores(lambda q: [c.id for c, _ in index.search(q, everything)]),
        "word_overlap_baseline": retrieval_scores(lambda q: overlap_search(index, q)),
        "source_checker": checker_scores(index),
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
