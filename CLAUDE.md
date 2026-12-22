# Project conventions

<!-- The agent reads this at the start of every session. Keep it short and current.
     Graded: does it reflect how the team actually works? -->

## What this repository is
Week 4 lab: answers questions about CPSC 415 from the course's Markdown pages with retrieval (local nomic-embed-text embeddings, a free OpenRouter chat model). Design: [spec.md](spec.md); plan: [plan.md](plan.md).

## Commands
```
ollama serve &                 # embeddings server, must be running
python3 index.py               # build index.json from ../ai-integration-course
python3 ask.py "question"      # needs OPENROUTER_API_KEY, CHAT_BASE_URL, CHAT_MODEL
python3 eval.py                # five questions, with and without retrieval
```

## Conventions
Team conventions (team: Kuany Kuany, Jeevan Gowda Kumaraswamy, Abdel-Rhamane Sidally Toure):
- Python 3.12+. Key only from `OPENROUTER_API_KEY`. This individual lab uses free `:free` models because my account has no credits.
- File names lowercase with underscores; tests, if any, `test_<module>.py`.
- Stage files by name when committing; never `git commit -am`.

## Working rules

For an introductory lab, follow its explicitly assigned stages; the full chain below applies to major projects. Week 1 uses its own minimal repository.

- Write or update `intent/` and `spec.md` before code. Get `plan.md` approved before implementing.
- One feature per branch and pull request. Never push to `main` directly.
- Never commit `.env` or `.claude/settings.local.json`.
- This is the Week 4 introductory lab. Stages assigned: intent, spec, and plan.
  No branches or pull requests yet. Commit to main.
- Libraries and build tools are allowed (pip or uv, Gradle or Maven). Name
  each dependency in spec.md with the reason for it. A RAG framework such as
  LangChain, LangChain4j, or Spring AI is fine, but the program must print
  the chunks it retrieved and their scores for every answer.
- The documents are the course repository at ../ai-integration-course:
  syllabus.md, assignments/, and weeks/01 through weeks/03 (the course as it
  stood before this lab). Skip weeks/04. Never copy the pages into this repo.

## Common mistakes
Things the agent got wrong before and must not repeat. Add to this list as they happen.
