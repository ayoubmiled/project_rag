import re
from pathlib import Path

import fitz


HEADER_RE = re.compile(r"Journal Officiel de la R[ée]publique Tunisienne", re.I)


def load_pdf(path: Path) -> list[tuple[int, str]]:
    """Extrait le texte page par page."""
    pages = []
    with fitz.open(path) as doc:
        for i, page in enumerate(doc, start=1):
            pages.append((i, page.get_text("text")))
    return pages


def clean_lines(text: str) -> list[str]:
    """Supprime les en-têtes, pieds de page et numéros isolés."""
    lines = []
    for line in text.splitlines():
        line = line.strip()
        if not line or HEADER_RE.search(line):
            continue
        if re.fullmatch(r"\d{1,4}", line):
            continue
        lines.append(line)
    return lines
