import json
import math
import os
import urllib.error
import urllib.request

EMBED_BASE_URL = os.environ.get("EMBED_BASE_URL", "http://localhost:11434/v1")
EMBED_MODEL = os.environ.get("EMBED_MODEL", "nomic-embed-text")


class RagError(Exception):
    pass


def embed(texts, kind):
    """Embed a list of texts. kind is "document" for chunks or "query" for a question.
    nomic-embed-text expects these prefixes to rank well."""
    prefix = "search_document: " if kind == "document" else "search_query: "
    body = {"model": EMBED_MODEL, "input": [prefix + t for t in texts]}
    request = urllib.request.Request(
        EMBED_BASE_URL.rstrip("/") + "/embeddings",
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(request) as response:
            data = json.load(response)
    except urllib.error.HTTPError as e:
        raise RagError(f"embedding HTTP {e.code}: {e.read().decode('utf-8', 'replace')}")
    except urllib.error.URLError:
        raise RagError(f"could not reach the embedding server at {EMBED_BASE_URL}; start Ollama")
    return [item["embedding"] for item in data["data"]]


def cosine(a, b):
    """Cosine similarity: 1.0 means same direction (same meaning), near 0 means unrelated."""
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))
