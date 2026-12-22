# Intent: ask the course

## Goal
A command-line program that answers a question about CPSC 415 using only the course's own Markdown pages, lists the pages it used as file paths at the end, and replies "I can't find that in the course documents" when the pages don't contain the answer.

## Who it is for
Me, as a student in the course: instead of searching the syllabus, assignment sheets, and weekly handouts by hand for a due date or a policy, I ask one question and get the answer with the pages to check.

## Constraints
- Documents: `syllabus.md`, `assignments/`, and `weeks/01` through `weeks/03` from my clone of the course repository at `../ai-integration-course`. Pages are read from there, never copied into this repository.
- Embeddings come from a local model through Ollama (`nomic-embed-text`), because the free OpenRouter embedding models were down and my account has no credits.
- Answers are written by a free OpenRouter chat model, with the key from `OPENROUTER_API_KEY`.
- For every answer, the program prints the chunks it retrieved and their scores.
- Citations are file paths listed at the end, for example `Sources: syllabus.md, weeks/03/lab.md`.
- If the pages answer only part of a question, the program answers that part and says what it could not find.
- Libraries are allowed if each one is named in the spec with its reason.

## Not in scope
- A web page or chat history; one question per run.
- Pages outside the folders listed above (including `weeks/04` and later).
- Choosing between pages that disagree; the program reports what it retrieved. (Step 4 of the lab only asks for a described fix.)
- Rebuilding the index automatically; it is rebuilt only when I run the indexer.

## Success looks like
1. A question with a clear answer in one page (a due date, a grade weight) is answered correctly, with that page listed.
2. A question the pages cannot answer gets exactly "I can't find that in the course documents."
3. The retrieved chunks and their scores are printed, so I can see why it answered what it did.

## Open questions
None. Resolved in review: a partial answer is given with what's missing stated; the index is rebuilt only by running the indexer.

**Approved by:** Abdel-Rhamane Sidally Touré, December 22, 2026
