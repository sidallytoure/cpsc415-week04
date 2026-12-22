# Spec

## Intent
[`intent/ask-the-course.md`](intent/ask-the-course.md).

## Components

### Indexer (`index.py`)
- **What it does:** reads every `.md` file in `syllabus.md`, `assignments/`, and `weeks/01`–`weeks/03` of `../ai-integration-course`; splits each page into chunks at Markdown headings; embeds each chunk; writes `index.json` with each chunk's source path, heading, text, and vector. Prints the number of pages and chunks.
- **Language:** Python 3.12+. **Why:** same language as Weeks 2 and 3, so the request code carries over. Java was the alternative; it would need a JSON library and a build tool for no gain at this size.
- **Model:** `nomic-embed-text` (embedding model, 768 numbers per text), run locally through Ollama at `http://localhost:11434/v1`. **Why:** the course's `openai/text-embedding-3-small` needs purchased credits, and the free OpenRouter embedding models (`nvidia/nemotron-3.5-embed-1b:free`, `-8b:free`) failed on December 22 (400 "DEGRADED", 504 timeout). nomic-embed-text is free, small enough for 8 GB of RAM, and named in the course setup guide. It expects a prefix: chunks are embedded as `search_document: <text>`.
- **Interfaces:** `python3 index.py` → writes `index.json`. Environment: `EMBED_BASE_URL` (default `http://localhost:11434/v1`), `EMBED_MODEL` (default `nomic-embed-text`), `COURSE_DIR` (default `../ai-integration-course`).
- **Dependencies:** none outside the standard library (`json`, `urllib.request`, `pathlib`, `math`). Libraries are allowed this week, but a RAG framework would hide the ranking step the lab asks me to explain, and the work is small: one HTTP call and a loop.

### Asker (`ask.py`)
- **What it does:** embeds the question (as `search_query: <question>`), scores every chunk in `index.json` by cosine similarity, takes the top 3, prints them with scores and sources, then sends the question and those 3 excerpts to a chat model. The system prompt says to answer only from the excerpts, list the source paths at the end, and reply exactly "I can't find that in the course documents." when they don't contain the answer. With `--no-retrieval` it sends the question with no excerpts, for the comparison run.
- **Language:** Python 3.12+, for the same reasons as the indexer; it shares the embedding call.
- **Model:** `nvidia/nemotron-3-ultra-550b-a55b:free` through OpenRouter. **Why:** in Week 3 it passed 5/5 and always answered, while `nvidia/nemotron-3.5-lightning:free` returned empty replies when it reasoned too long. Both are free; paid class models need credits I don't have.
- **Interfaces:** `python3 ask.py "question"` and `python3 ask.py --no-retrieval "question"`. `python3 eval.py` runs `questions.json` both ways. Environment: `OPENROUTER_API_KEY`, `CHAT_BASE_URL`, `CHAT_MODEL`, plus the embedding variables above.
- **Dependencies:** none outside the standard library.

## Behavior
1. The indexer reads only the listed folders of the course clone and prints page and chunk counts; no page is copied into this repository.
2. Every answer is preceded by the 3 retrieved chunks, each with its score (higher is closer), source path, and heading.
3. An answer ends with `Sources:` and the file paths of the excerpts it used.
4. A question the pages cannot answer gets exactly "I can't find that in the course documents."
5. A question answered in part gets the part found plus a statement of what could not be found.
6. The eval runs five questions from `questions.json` (three single-page, one spread across pages, one unanswerable) with and without retrieval, and prints PASS or FAIL per question. A question passes when the answer contains its expected key phrase (for example `October 5`), or, for the unanswerable one, the "can't find" sentence.

## Failure handling
- **Ollama not running:** clear error "could not reach the embedding server at …; start Ollama", exit 1.
- **`index.json` missing:** the asker says to run `python3 index.py` first, exit 1.
- **Missing key or model variable:** clear error, exit 1, no call.
- **HTTP errors from OpenRouter** (401, 402, 429): status and message, exit 1, no retry. The eval records the question as FAIL with the status.
- **Empty reply from the chat model:** "Error: empty reply" with token counts; the eval records FAIL.
- **A hallucinated answer:** cannot be detected in code beyond the eval's key-phrase check; the printed chunks let me see whether the answer came from them.

## Cost estimate
Embedding is local: $0. About 24 pages, roughly 150 chunks. Each question sends about 3 chunks × 300 tokens plus the question, about 1,100 input tokens, and gets 100–500 output tokens. On the free chat model, $0 per question; a 10-call eval (5 questions × 2 modes) is about 11,000 input tokens, which at a typical paid price of $0.30 per million input tokens would be about a third of a cent.

## Out of scope
From the intent: a web page, chat history, pages outside the listed folders, automatic rebuilding of the index, and resolving pages that disagree. Also: a vector database (a JSON file and a loop are enough for ~150 chunks).
