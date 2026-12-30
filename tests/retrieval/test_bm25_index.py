from src.retrieval.bm25_index import Bm25Index
from src.retrieval.notes_loader import Passage


def test_rare_words_win_and_misses_are_left_out():
    index = Bm25Index(
        [
            Passage("a", "A", "agent agent loop"),
            Passage("b", "B", "agent canary"),
            Passage("c", "C", "agent tool"),
        ]
    )
    assert [p.id for p, _ in index.search("agent canary")][0] == "b"
    assert index.search("unrelated") == []
    assert len(index.search("agent", k=2)) == 2
