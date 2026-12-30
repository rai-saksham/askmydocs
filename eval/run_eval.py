"""Retrieval ablation, refusal accuracy and latency. Run: python -m eval.run_eval"""

import json
import statistics
import tempfile
import time
from datetime import date
from pathlib import Path

from app import config
from app.qa import REFUSAL, answer
from app.retriever import retrieve
from app.service import load_samples
from app.store import Store

HERE = Path(__file__).parent
lines = (HERE / "questions.jsonl").read_text(encoding="utf-8").splitlines()
questions = [json.loads(line) for line in lines if line.strip()]
store = Store(tempfile.mkdtemp())
load_samples(store)
answerable = [q for q in questions if q["gold"]]
unanswerable = [q for q in questions if not q["gold"]]

out = [
    f"# Results ({date.today()}, n={len(questions)}, directional)",
    "",
    f"Provider: {config.LLM_PROVIDER} {config.LLM_MODEL or '(default)'}; "
    f"embeddings: {config.EMBEDDING_MODEL}; reranker: {config.RERANK_MODEL}; "
    f"chunks: {config.CHUNK_SIZE}/{config.CHUNK_OVERLAP}; top-k: {config.TOP_K}; "
    f"threshold: {config.REFUSAL_THRESHOLD}",
    "",
    "| Mode | Hit-rate@5 | Recall@5 |",
    "|---|---|---|",
]
for mode in ("vector", "hybrid", "hybrid_rerank"):
    hit, recall = [], []
    for q in answerable:
        found = {(h["source"], h["page"]) for h in retrieve(store, q["question"], 5, mode)}
        gold = {tuple(g) for g in q["gold"]}
        hit.append(bool(gold & found))
        recall.append(len(gold & found) / len(gold))
    out.append(f"| {mode} | {statistics.mean(hit):.2f} | {statistics.mean(recall):.2f} |")

rows = []
for q in questions:
    r = answer(store, q["question"])
    rows.append({**q, **r})
    time.sleep(10)  # stay under free-tier rate limits
refused = sum(r["answer"] == REFUSAL for r in rows if not r["gold"])
out += [
    "",
    f"Refusal accuracy: {refused}/{len(unanswerable)}",
    f"Latency p50: {statistics.median(r['latency_ms'] for r in rows)} ms",
]
(HERE / "results.md").write_text("\n".join(out) + "\n", encoding="utf-8")
with (HERE / "answers.jsonl").open("w", encoding="utf-8") as f:
    f.writelines(json.dumps(r) + "\n" for r in rows)
print("\n".join(out))
