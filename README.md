# Week 4: Ask the course

Answers questions about CPSC 415 from the course's own Markdown pages, prints the chunks it retrieved with their scores, lists the pages it used, and says "I can't find that in the course documents." when they don't have the answer. Chain: [intent](intent/ask-the-course.md) → [spec](spec.md) → [plan](plan.md). Results: [CHECKS.md](CHECKS.md).

## How to run

Python 3.12+, standard library only. Embeddings run locally in [Ollama](https://ollama.com); answers come from a free OpenRouter model.

```zsh
# once
brew install ollama
ollama serve &                     # keep it running
ollama pull nomic-embed-text

# build the index from ../ai-integration-course (not committed; rebuild any time)
python3 index.py

# ask
read -s "OPENROUTER_API_KEY?Paste your OpenRouter key (hidden): "
export OPENROUTER_API_KEY
export CHAT_BASE_URL=https://openrouter.ai/api/v1
export CHAT_MODEL="nvidia/nemotron-3-ultra-550b-a55b:free"
python3 ask.py "When is the Week 3 lab due?"
python3 ask.py --no-retrieval "When is the Week 3 lab due?"
python3 eval.py                    # the five questions, with and without retrieval
```

Optional: `COURSE_DIR` (default `../ai-integration-course`), `EMBED_BASE_URL` (default `http://localhost:11434/v1`), `EMBED_MODEL` (default `nomic-embed-text`). `index.json` is in `.gitignore`: it is 1.9 MB of numbers and `python3 index.py` rebuilds it in seconds.

## The five questions

| # | Question | What it catches |
|---|---|---|
| 1 | When is the Week 2 chat client due? | A fact in one page: a due date |
| 2 | Portfolio's share of the grade? | A fact in a table: a grade weight |
| 3 | Which variable sets the model in the Week 2 lab? | A lab step |
| 4 | What is due on Monday, September 28? | An answer spread across pages (assignment + certificate) |
| 5 | Name of the teaching assistant? | Something the pages don't say; must be refused |

## With and without retrieval

**With retrieval: 5/5. Without: 1/5** (only the refusal question passed). With the excerpts the model answered every answerable question and cited the right page; without them it said "I can't find that" every time instead of guessing. Details and chunk scores are in `CHECKS.md`.

## Stale page

Asked which Xiaomi MiMo model the course uses as the fallback or second model, the program answered with both `mimo-v2.5` (from the unedited Week 1 setup page) and `mimo-v2.6-flash` (Week 3 lab), presenting both as current. The older chunk ranked second at 0.667. A fix: put each page's last-changed date from `git log` in its chunks and tell the model that the newest excerpt wins when they disagree.

## Decisions and corrections

- **Spec correction:** the draft retrieved the top 5 chunks; I changed it to the top 3 for shorter prompts and less noise. The eval still passed 5/5.
- **Plan questions** I asked before approving, with answers and the resulting change, are in `plan.md` under "Questions asked before approval". The chunk-size answer led to merging sections under 200 characters.
- **Local embeddings:** the course uses `openai/text-embedding-3-small`, which needs credits; the free OpenRouter embedding models were down (400 "DEGRADED", 504), so I used `nomic-embed-text` in Ollama, an option the setup guide names.

## One line I can explain

```python
scored.sort(key=lambda pair: pair[0], reverse=True)
```

In `retrieve()` in `ask.py`: `scored` is a list of `(score, chunk)` pairs, where the score is the cosine similarity between the question's vector and the chunk's vector (`cosine()` in `rag.py`: the dot product divided by the two lengths, so 1.0 means pointing the same way). Sorting by `pair[0]` with `reverse=True` puts the most similar chunk first, and the next line keeps the top 3. Those are the chunks printed with their scores and sent to the model.

## Harness

Coding agent: Claude Code (Claude Opus 5.5) in VS Code, not `orclaude`. The agent ran all checks with my key.
