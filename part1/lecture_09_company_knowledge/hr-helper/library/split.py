"""Cuts the handbook into sections. Each section keeps its name, its dates and its readers."""

from dataclasses import asdict, dataclass
from pathlib import Path

FOLDER = Path(__file__).parent.parent / "handbook"


@dataclass
class Section:
    source: str         # Leave rules 2026, 5. When your child is ill
    text: str
    valid_from: str     # 2026-01-01
    valid_to: str
    readers: str        # everybody, or managers


def read_file(path: Path) -> list[Section]:
    _, head, body = path.read_text().split("---\n", 2)
    facts = dict(line.split(": ", 1) for line in head.strip().split("\n"))
    title = facts.pop("title")
    sections = []
    for part in body.split("\n## ")[1:]:
        heading, text = part.split("\n", 1)
        sections.append(Section(f"{title}, {heading}", text.strip(), **facts))
    return sections


def all_sections() -> list[Section]:
    return [section for path in sorted(FOLDER.glob("*.md")) for section in read_file(path)]


if __name__ == "__main__":
    for section in all_sections():
        print(section.source, "|", section.valid_from, "|", section.readers)
    print(asdict(section))
