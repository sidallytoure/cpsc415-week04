import json
import os
import sys
import urllib.error
import urllib.request

from rag import RagError, cosine, embed

TOP_K = 3
CANT_FIND = "I can't find that in the course documents."

SYSTEM_PROMPT = f"""You answer questions about the course CPSC 415 using only the excerpts given.
- If the excerpts do not contain the answer, reply exactly: {CANT_FIND}
- If they contain only part of the answer, give that part and say what you could not find.
- Do not use outside knowledge.
- End with a line "Sources:" followed by the file paths of the excerpts you used, comma-separated."""

NO_RETRIEVAL_PROMPT = f"""You answer questions about the course CPSC 415, taught at Trinity College in Fall 2026.
If you do not know the answer, reply exactly: {CANT_FIND}"""


class AskError(Exception):
    pass


def retrieve(question, k=TOP_K):
    """Rank every chunk by cosine similarity to the question; return the top k as (score, chunk)."""
    if not os.path.exists("index.json"):
        raise AskError("index.json not found; run python3 index.py first")
    with open("index.json") as f:
        chunks = json.load(f)
    try:
        query = embed([question], "query")[0]
    except RagError as e:
        raise AskError(str(e))
    scored = [(cosine(query, c["vector"]), c) for c in chunks]
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return scored[:k]


def chat(system, user):
    """Send one request to the chat model. Returns (answer, usage, model)."""
    api_key = os.environ.get("OPENROUTER_API_KEY")
    base_url = os.environ.get("CHAT_BASE_URL")
    model = os.environ.get("CHAT_MODEL")
    for name, value in [("OPENROUTER_API_KEY", api_key), ("CHAT_BASE_URL", base_url), ("CHAT_MODEL", model)]:
        if not value:
            raise AskError(f"{name} is not set")
    body = {
        "model": model,
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
        "max_tokens": 1500,
    }
    request = urllib.request.Request(
        base_url.rstrip("/") + "/chat/completions",
        data=json.dumps(body).encode("utf-8"),
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(request) as response:
            data = json.load(response)
    except urllib.error.HTTPError as e:
        raise AskError(f"HTTP {e.code}: {e.read().decode('utf-8', 'replace')}")
    except urllib.error.URLError as e:
        raise AskError(f"could not reach {base_url}: {e.reason}")
    usage = data.get("usage", {})
    answer = data["choices"][0]["message"].get("content")
    if not answer or not answer.strip():
        raise AskError(f"empty reply (tokens in {usage.get('prompt_tokens')}, out {usage.get('completion_tokens')})")
    return answer.strip(), usage, data.get("model")


def ask(question, use_retrieval=True, show=print):
    """Answer one question. Prints the retrieved chunks (with retrieval) and returns (answer, results)."""
    if not use_retrieval:
        answer, usage, model = chat(NO_RETRIEVAL_PROMPT, question)
        return answer, []

    results = retrieve(question)
    show("Retrieved chunks:")
    for score, chunk in results:
        show(f"  {score:.3f}  {chunk['source']} > {chunk['heading']}")
    excerpts = "\n\n".join(
        f"[Excerpt from {c['source']}, section \"{c['heading']}\"]\n{c['text']}" for _, c in results
    )
    answer, usage, model = chat(SYSTEM_PROMPT, f"Excerpts:\n\n{excerpts}\n\nQuestion: {question}")
    return answer, results


if __name__ == "__main__":
    args = sys.argv[1:]
    use_retrieval = "--no-retrieval" not in args
    args = [a for a in args if a != "--no-retrieval"]
    if not args:
        sys.exit('Error: no question given. Usage: python3 ask.py [--no-retrieval] "question"')
    try:
        answer, _ = ask(args[0], use_retrieval)
    except AskError as e:
        sys.exit(f"Error: {e}")
    print()
    print(answer)
