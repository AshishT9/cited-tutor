"""Read Markdown notes and split them at '## ' headings."""

import logging
import re
from dataclasses import dataclass
from pathlib import Path

from src.utils.exceptions import ConfigError

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class Passage:
    id: str
    title: str
    text: str

    @property
    def full_text(self) -> str:
        return f"{self.title}. {self.text}"


def load_notes(folder: Path) -> list[Passage]:
    passages = []
    for path in sorted(folder.glob("*.md")):
        try:
            content = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            logger.exception("Could not read notes", extra={"file": path.name})
            raise ConfigError(f"Could not read {path.name}") from exc
        sections = re.split(r"^## +", content, flags=re.MULTILINE)[1:]
        for number, section in enumerate(sections, 1):
            title, _, body = section.partition("\n")
            if body.strip():
                passages.append(Passage(f"{path.stem}-{number}", title.strip(), body.strip()))
    if not passages:
        raise ConfigError(f"No '## ' sections found in {folder}")
    logger.info("Notes loaded", extra={"passages": len(passages)})
    return passages
