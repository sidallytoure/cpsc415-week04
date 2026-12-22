# Checks

All runs were made by the coding agent (Claude Code) with my key on December 22, 2026. Embeddings: `nomic-embed-text` in local Ollama. Answers: `nvidia/nemotron-3-ultra-550b-a55b:free` through OpenRouter. Index: 24 pages, 177 chunks, 768 numbers each. Top 3 chunks per question.

## Plan proofs

| Step | Proof | Observed | Pass/fail |
|---|---|---|---|
| 1 Embedding + cosine | Related pair scores higher than unrelated | "Week 3 lab due Oct 5" vs "deadline for third week… early October": 0.805; vs a cookie sentence: 0.517 and 0.547 | Pass |
| 2 Chunking | 24 pages; largest ≤ 1,500 chars; smallest ≥ 200 except a page's last section | 24 pages, 177 chunks, 122–1,494 chars. First try left heading-only chunks of 23 and 33 chars (`week07-voice.md`); fixed by splitting long lists at line breaks and joining small pieces to a neighbour. Two exceptions remain: 122 chars (`syllabus.md`) and 126 chars (`weeks/01/lab.md`), each between two pieces too large to join without passing 1,500 | Pass, with 2 recorded exceptions |
| 3 Index | `index.json`, about 150 chunks × 768 | 177 chunks × 768, 1.9 MB, built in about 7 s | Pass |
| 4 Ask with retrieval | Top chunk from the Week 3 sheet; answer has "October 5" and cites it | Top chunk `assignments/week03-structured-output.md` (0.781); answer "Monday, October 5, 2026, at 1:30 PM"; Sources: that file | Pass |
| 5 Ask without retrieval | No chunks; a guess or can't-find | No chunks; "I can't find that in the course documents." | Pass |

## Five-question eval

| # | Question | Purpose | With retrieval | Without retrieval |
|---|---|---|---|---|
| 1 | When is the Week 2 chat client due? | One page: a due date | PASS: "September 28, 2026, 1:30 PM"; top chunk `assignments/week02-chat-client.md` (0.858) | FAIL: can't find |
| 2 | Portfolio's share of the grade? | One page: a grade weight | PASS: "25%"; chunks `portfolio.md`, `syllabus.md > Grading` | FAIL: can't find |
| 3 | Which variable sets the model in the Week 2 lab? | One page: a lab step | PASS: `CHAT_MODEL`; chunks from the Week 2 sheet and `weeks/02/lab.md` | FAIL: can't find |
| 4 | What is due on Monday, September 28? | Spread across pages | PASS: Week 2 submission and AI Fluency certificate; top chunk `weeks/02/README.md > Due today` | FAIL: can't find |
| 5 | Name of the teaching assistant? | Not in the pages | PASS: "I can't find that in the course documents." | PASS: same |
| | **Total** | | **5/5** | **1/5** |

**The difference:** with the excerpts the model answered all four answerable questions with the right page cited. Without them it said "can't find" every time: the prompt told it to admit not knowing, and it did not guess dates.

**Notes on two passes:**
- Question 4 passed, but less "spread" than intended: `weeks/02/README.md` happens to list both items in one section, so the answer did not need two pages.
- Question 5's answer added a `Sources:` line after "can't find", citing chunks it did not use. The refusal is right; the citation is noise.

## Stale page (lab step 4)

Question: "Which Xiaomi MiMo model does this course use as the fallback or second model?" Asked twice, same result both times.

- **Retrieved:** `weeks/03/lab.md > 4. The second model` (0.766), `weeks/01/setup.md > 1. Accounts and a small budget` (0.667), `weeks/02/setup.md > 3. Optional: a local model` (0.599).
- **Answer:** both models, as if both were current: `xiaomi/mimo-v2.5` as the "instructor fallback" (from the Week 1 setup page) and `xiaomi/mimo-v2.6-flash` as the Week 3 second model. It did not say which one is current.
- **What misled it:** the Week 1 setup chunk, written before the model changed on September 28 and never edited, ranks second and is treated as equally true.
- **One way to prefer the current page:** store each page's last-changed date (from `git log -1 --format=%cs -- <file>`) in its chunks, show the date in each excerpt, and tell the model that when excerpts disagree, the newest one wins and the older one should be mentioned as superseded. Not implemented (out of scope in the intent).
