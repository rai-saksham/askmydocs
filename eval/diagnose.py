import json
import tempfile
from pathlib import Path

from app.qa import REFUSAL
from app.retriever import retrieve
from app.service import load_samples
from app.store import Store

text = Path("eval/answers.jsonl").read_text(encoding="utf-8")
rows = [json.loads(line) for line in text.splitlines()]
store = Store(tempfile.mkdtemp())
load_samples(store)
files = set(store.documents())
answerable = [r for r in rows if r["gold"]]
print("Refused but answerable:", sum(r["answer"] == REFUSAL for r in answerable))

for r in answerable:
    gold = {tuple(g) for g in r["gold"]}
    found = [(h["source"], h["page"]) for h in retrieve(store, r["question"])]
    if not gold & set(found):
        print(f"\nQ{r['id']}: {r['question']}\n  gold: {gold}\n  got:  {found}")
        missing = [s for s, _ in gold if s not in files]
        if missing:
            print("  FILENAME NOT IN INDEX:", missing)

print("\nIndexed files:", files)
