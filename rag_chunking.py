import re

from rag_config import MAX_CHUNK_CHARS
from rag_loader import clean_lines
from rag_models import Chunk


ARRETE_START = re.compile(r"^(Arrêté|Décret|Loi|Décision|Circulaire)\b", re.I)
ARRETE_BODY_START = re.compile(r"^Le ministre\b|^Le Président\b|^Vu\b", re.I)
CHAPITRE_RE = re.compile(r"^CHAPITRE\b", re.I)
ARTICLE_RE = re.compile(r"^(Article premier|Art(?:icle)?\.?\s*\d+(?:\s*(?:bis|ter))?)\s*[.\-–:]\s*(.*)", re.I)
SIGNATURE_RE = re.compile(r"^(Tunis|Carthage),?\s+le\b", re.I)


def split_long(text: str, max_chars: int) -> list[str]:
    if len(text) <= max_chars:
        return [text]
    parts, current = [], ""
    for sentence in re.split(r"(?<=[.;:])\s+", text):
        if len(current) + len(sentence) > max_chars and current:
            parts.append(current.strip())
            current = ""
        current += sentence + " "
    if current.strip():
        parts.append(current.strip())
    return parts


def chunk_document(pages: list[tuple[int, str]], source: str) -> list[Chunk]:
    chunks: list[Chunk] = []
    arrete_title = ""
    chapitre = ""
    article_label = ""
    article_lines: list[str] = []
    article_page = 1
    collecting_title = False
    in_signature = False

    def flush():
        nonlocal article_label, article_lines
        if not article_lines:
            return
        body = " ".join(article_lines).strip()
        for j, part in enumerate(split_long(body, MAX_CHUNK_CHARS)):
            context = f"{arrete_title} | {chapitre} | {article_label}".strip(" |")
            chunks.append(Chunk(
                text=f"{context}\n{part}",
                metadata={
                    "source": source,
                    "page": article_page,
                    "arrete": arrete_title,
                    "chapitre": chapitre,
                    "article": article_label,
                    "part": j,
                },
            ))
        article_label, article_lines = "", []

    for page_num, raw in pages:
        for line in clean_lines(raw):
            if ARRETE_START.match(line) and not line.lower().startswith("vu"):
                flush()
                arrete_title = line
                chapitre = ""
                collecting_title = True
                in_signature = False
                continue
            if collecting_title:
                if ARRETE_BODY_START.match(line):
                    collecting_title = False
                else:
                    arrete_title += " " + line
                    continue

            if SIGNATURE_RE.match(line):
                flush()
                in_signature = True
                continue
            if in_signature:
                continue

            if CHAPITRE_RE.match(line):
                flush()
                chapitre = line
                continue

            match = ARTICLE_RE.match(line)
            if match:
                flush()
                article_label = match.group(1)
                article_lines = [match.group(2)]
                article_page = page_num
                continue

            if article_label:
                article_lines.append(line)

    flush()
    return chunks
