import json

from ask import AskError, ask

with open("questions.json") as f:
    questions = json.load(f)


def passes(answer, expect):
    """Each expected item must appear in the answer; "a|b" means either a or b. Case is ignored."""
    text = answer.lower().replace("’", "'")
    return all(any(option.lower() in text for option in item.split("|")) for item in expect)


for use_retrieval in (True, False):
    mode = "WITH retrieval" if use_retrieval else "WITHOUT retrieval"
    print(f"===== {mode}")
    passed = 0
    for number, q in enumerate(questions, start=1):
        lines = []
        try:
            answer, results = ask(q["question"], use_retrieval, show=lines.append)
        except AskError as e:
            print(f"FAIL  {number}  error: {e}")
            continue
        ok = passes(answer, q["expect"])
        passed += ok
        print(f"{'PASS' if ok else 'FAIL'}  {number}  {q['question']}")
        for score, chunk in results:
            print(f"        {score:.3f}  {chunk['source']} > {chunk['heading']}")
        print("        answer: " + " ".join(answer.split())[:300])
    print(f"{mode}: passed {passed}/{len(questions)}\n")
