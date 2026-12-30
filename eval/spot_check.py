import json
import tempfile
from pathlib import Path

from app import config
from app.qa import answer
from app.service import load_samples
from app.store import Store

lines = Path("eval/questions.jsonl").read_text(encoding="utf-8").splitlines()
questions = [json.loads(line) for line in lines if line.strip()]
out = Path(f"eval/spot_{config.LLM_PROVIDER}_topk{config.TOP_K}.jsonl")
saved = out.read_text(encoding="utf-8").splitlines() if out.exists() else []
done = {json.loads(line)["id"] for line in saved}

store = Store(tempfile.mkdtemp())
load_samples(store)
for q in questions:
    if q["id"] >= 20 and q["id"] not in done:
        result = answer(store, q["question"])
        with out.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"id": q["id"], **result}) + "\n")
        print(q["id"], result["answer"], "\n")
