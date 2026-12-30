import pytest

from src.retrieval.notes_loader import load_notes
from src.utils.exceptions import ConfigError


def test_splits_at_headings_and_skips_empty_ones(tmp_path):
    (tmp_path / "a.md").write_text("# T\nintro\n## One\nfirst\n## Empty\n\n## Two\nsecond\n")
    assert [(p.id, p.title, p.text) for p in load_notes(tmp_path)] == [
        ("a-1", "One", "first"),
        ("a-3", "Two", "second"),
    ]


def test_unusable_notes_stop_startup(tmp_path):
    with pytest.raises(ConfigError):
        load_notes(tmp_path)
    (tmp_path / "bad.md").write_bytes(b"\xff\xfe## x")
    with pytest.raises(ConfigError, match=r"bad\.md"):
        load_notes(tmp_path)
