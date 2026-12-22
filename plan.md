# Plan

## Files to create or change
| File | Purpose |
|---|---|
| `rag.py` | Shared code: the embedding call (Ollama) and cosine similarity |
| `index.py` | Indexer: read pages, split into chunks, embed, write `index.json` |
| `ask.py` | Asker: embed question, rank chunks, print top 3 with scores, ask the chat model; `--no-retrieval` mode |
| `questions.json` | The five eval questions with expected key phrases |
| `eval.py` | Runs the five questions with and without retrieval, prints PASS/FAIL |
| `.gitignore` | Add `index.json` (rebuildable, about 2 MB of numbers) |
| `CHECKS.md`, `README.md` | Results and explanation |

## Order of work
1. **`rag.py`: embedding call and cosine similarity.** Embed three short test sentences; check two on the same topic score higher with each other than with the third.
2. **`index.py`: chunking.** Split at Markdown headings (`#`, `##`, `###`); a section longer than 1,500 characters is split again at blank lines. Each chunk keeps its source path and heading, and the text sent to the embedder starts with `<path> > <heading>` so a chunk knows which page it came from. Print the chunk count per page before embedding anything.
3. **`index.py`: embed and save.** Embed all chunks, write `index.json`, print page and chunk totals.
4. **`ask.py` with retrieval.** Rank, print top 3, call the chat model, print the answer.
5. **`ask.py --no-retrieval`.** Same question, no excerpts.
6. **`questions.json` and `eval.py`.** Run with and without retrieval.
7. **Stale-page question** (lab step 4), then `CHECKS.md` and `README.md`.

## Risks
- **Wrong folder → tiny index.** If `COURSE_DIR` is wrong, every answer becomes "can't find that". Noticed in step 2: the indexer prints pages per folder, and it must be 24 pages.
- **Chunk size.** 1,500 characters (about 350 tokens) is under nomic-embed-text's 2,048-token limit and keeps one section, such as a due date with its assignment, together. Too large and a chunk mixes topics, so its vector is vague. Too small and a date gets cut off from its assignment's name. Checked in step 2 by printing the largest and smallest chunks.
- **Only 3 chunks.** The spec retrieves 3, so the spread-across-two-pages question may miss one of the pages. If it fails, the printed chunks will show whether the second page was in fourth place or lower. That is a recorded finding, not something to tune until it passes.
- **Pages that disagree.** The model sees whatever was retrieved and may cite either page. This is the step 4 stale-page test; out of scope to fix (intent).
- **Ollama not running.** Every embedding fails. `rag.py` prints a clear "start Ollama" error.
- **Free chat model rate-limited (429) or empty.** The eval records FAIL with the reason; no retries (spec). Blast radius: one eval row, rerun later.
- **Missing prefixes.** nomic-embed-text ranks worse without `search_document:` and `search_query:`. Both are set in one place in `rag.py`.

## Proof
1. Step 1: the related pair of test sentences scores higher than the unrelated pair (printed numbers).
2. Step 2: chunk counts printed per page; 24 pages; largest chunk ≤ 1,500 characters.
3. Step 3: `index.json` exists; the indexer prints about 150 chunks with 768 numbers each.
4. Step 4: `python3 ask.py "When is the Week 3 lab due?"` prints 3 chunks, the top one from `assignments/week03-structured-output.md`, and an answer containing "October 5" with that path under Sources.
5. Step 5: the same question with `--no-retrieval` prints no chunks; the answer is a guess or "can't find".
6. **Step 6, the five-question eval:** `python3 eval.py` prints PASS/FAIL for each of the five questions in both modes and a summary per mode. Success means the unanswerable question gets "I can't find that in the course documents." with retrieval, and retrieval passes more questions than no retrieval.
7. Step 7: the stale-page answer, its cited chunks, and a proposed fix are written in `CHECKS.md`.

## Subagents and parallel work
None. The steps depend on each other and are small.

**Approved by:** <your name>, <date>
