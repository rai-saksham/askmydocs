# Results (2026-12-30, n=30, directional)

Provider: gemini gemini-3.5-flash-lite; embeddings: BAAI/bge-small-en-v1.5; reranker: cross-encoder/ms-marco-MiniLM-L-6-v2; chunks: 800/120; top-k: 5; threshold: -5.0

| Mode | Hit-rate@5 | Recall@5 |
|---|---|---|
| vector | 0.54 | 0.49 |
| hybrid | 0.79 | 0.67 |
| hybrid_rerank | 0.79 | 0.72 |

Refusal accuracy: 6/6
Latency p50: 6010.5 ms
