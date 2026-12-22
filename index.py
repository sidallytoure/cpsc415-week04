import json
import os
import sys
from pathlib import Path

from rag import RagError, embed

COURSE_DIR = Path(os.environ.get("COURSE_DIR", "../ai-integration-course"))
SOURCES = ["syllabus.md", "assignments", "weeks/01", "weeks/02", "weeks/03"]
MAX_CHARS = 1500
MIN_CHARS = 200


def find_pages():
    pages = []
    for source in SOURCES:
        path = COURSE_DIR / source
        pages += [path] if path.is_file() else sorted(path.glob("*.md"))
    return pages


def split_sections(text):
    """Split a page at Markdown headings. Returns a list of (heading, text)."""
    sections = []
    heading, lines = "(top)", []
    in_code = False
    for line in text.splitlines():
        if line.startswith("```"):
            in_code = not in_code
        if not in_code and line.startswith("#"):
            if "".join(lines).strip():
                sections.append((heading, "\n".join(lines).strip()))
            heading, lines = line.lstrip("#").strip(), [line]
        else:
            lines.append(line)
    if "".join(lines).strip():
        sections.append((heading, "\n".join(lines).strip()))
    return sections


def merge_small(sections):
    """Merge a section shorter than MIN_CHARS into the next one."""
    merged = []
    carry_heading, carry_text = None, ""
    for heading, text in sections:
        if carry_text:
            heading, text = carry_heading, carry_text + "\n\n" + text
        if len(text) < MIN_CHARS:
            carry_heading, carry_text = heading, text
        else:
            merged.append((heading, text))
            carry_text = ""
    if carry_text:
        merged.append((carry_heading, carry_text))
    return merged


def split_long(heading, text):
    """Split a section longer than MAX_CHARS at blank lines (and long lists or tables at line breaks)."""
    units = []
    for paragraph in text.split("\n\n"):
        if len(paragraph) <= MAX_CHARS:
            units.append(paragraph)
        else:
            units += paragraph.split("\n")

    pieces, current = [], ""
    for unit in units:
        while len(unit) > MAX_CHARS:  # a single line longer than the limit is cut by length
            cut, unit = unit[:MAX_CHARS], unit[MAX_CHARS:]
            pieces += [current] if current else []
            pieces.append(cut)
            current = ""
        joined = current + "\n\n" + unit if current else unit
        if current and len(joined) > MAX_CHARS:
            pieces.append(current)
            current = unit
        else:
            current = joined
    if current:
        pieces.append(current)

    # Join a small piece to a neighbour when the result still fits.
    i = 0
    while i < len(pieces):
        if len(pieces[i]) < MIN_CHARS and len(pieces) > 1:
            if i + 1 < len(pieces) and len(pieces[i]) + len(pieces[i + 1]) + 2 <= MAX_CHARS:
                pieces[i:i + 2] = [pieces[i] + "\n\n" + pieces[i + 1]]
                continue
            if i > 0 and len(pieces[i - 1]) + len(pieces[i]) + 2 <= MAX_CHARS:
                pieces[i - 1:i + 1] = [pieces[i - 1] + "\n\n" + pieces[i]]
                i -= 1
                continue
        i += 1
    return [(heading, p) for p in pieces]


def chunk_page(path):
    rel = path.relative_to(COURSE_DIR).as_posix()
    chunks = []
    for heading, text in merge_small(split_sections(path.read_text(encoding="utf-8"))):
        for h, piece in split_long(heading, text):
            chunks.append({"source": rel, "heading": h, "text": piece})
    return chunks


if __name__ == "__main__":
    pages = find_pages()
    if not pages:
        sys.exit(f"Error: no pages found under {COURSE_DIR}; check COURSE_DIR")

    chunks = []
    for page in pages:
        page_chunks = chunk_page(page)
        print(f"{len(page_chunks):3} chunks  {page.relative_to(COURSE_DIR).as_posix()}")
        chunks += page_chunks
    sizes = [len(c["text"]) for c in chunks]
    print(f"{len(pages)} pages, {len(chunks)} chunks; sizes {min(sizes)}-{max(sizes)} characters")

    if "--dry-run" in sys.argv:
        sys.exit(0)

    # The text sent to the embedder starts with the page and heading so each chunk knows where it came from.
    try:
        vectors = []
        for i in range(0, len(chunks), 16):
            batch = chunks[i:i + 16]
            vectors += embed([f"{c['source']} > {c['heading']}\n{c['text']}" for c in batch], "document")
    except RagError as e:
        sys.exit(f"Error: {e}")
    for chunk, vector in zip(chunks, vectors):
        chunk["vector"] = vector

    with open("index.json", "w") as f:
        json.dump(chunks, f)
    print(f"Wrote index.json: {len(chunks)} chunks, {len(vectors[0])} numbers each")
