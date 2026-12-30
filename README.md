# AskMyDocs
 
![CI](https://github.com/rai-saksham/askmydocs/actions/workflows/ci.yml/badge.svg)
 
Upload PDFs, ask questions in chat, and get answers drawn from those documents, with **document and page citations**, or an "I don't know" when the system can't support an answer.
 
**Live demo:** https://askmydocsproject.streamlit.app/
 
> Please don't upload private or sensitive documents. Retrieved text is sent to an external LLM provider. The demo runs on free tiers, so it may be slow to wake or hit a daily limit.
 
![AskMyDocs answering a question with a page citation](assets/demo1.png)
 
## What it does
 
- **Multi-PDF upload**, plus bundled sample documents so you can try it without your own files
- **Hybrid retrieval:** vector search (Chroma) and keyword search (BM25), merged with Reciprocal Rank Fusion, then reranked by a cross-encoder
- **Cited answers:** an answer is rejected if it has no citation or cites a page that wasn't retrieved. This does not prove the page supports the claim.
- **Refusal:** it says it doesn't know when retrieval scores are too low, the model finds the context insufficient, or the citation check fails
- **Choice of LLM:** Groq, Gemini or local Ollama, set by environment variable (no automatic fallback)
 
## How it works
 
```
PDFs ─► extract pages (pypdf) ─► chunk (800 chars, 120 overlap)
     ─► embed locally (BAAI/bge-small-en-v1.5) ─► Chroma + BM25 index
 
Question ─► vector top-20 ─┐
                           ├─► RRF ─► rerank best 20 ─► top 5 ─► LLM ─► citation check
Question ─► BM25 top-20 ───┘
```
 
The LLM receives only the top 5 reranked chunks, not whole documents.
 
## Evaluation
 
30 questions over the sample documents: 18 factual, 6 multi-hop and 6 unanswerable. Measured on 30 December 2026. This is a small set, so treat the results as directional.
 
**Retrieval** (24 answerable questions, no LLM involved)
 
| Mode | Hit-rate@5 | Recall@5 |
|---|---|---|
| Vector only | 0.54 | 0.49 |
| Hybrid | 0.79 | 0.67 |
| Hybrid + rerank | 0.79 | 0.72 |
 
**Answering**
 
| Measure | Groq `openai/gpt-oss-120b` | Gemini `gemini-3.5-flash-lite` |
|---|---|---|
| Unanswerable questions refused | 6/6 | 6/6 |
| Answerable questions refused | 4/24 | 5/24 |
| Median latency (local machine) | 2.2 s | 6.0 s |
| Correctness (2 = correct, 1 = partial, 0 = wrong or refused) | 37/48 | not yet graded |
 
Correctness was graded with AI assistance against expected answers. Faithfulness has not been measured, and citations have only been spot-checked.
 
**Known failures (Groq run)**
 
- **Multi-part questions are the weak spot:** 1 of 6 correct, 4 refused, 1 wrong.
- **A valid citation can accompany a wrong answer:** one answer took a study mentioned inside a review to be a different paper in the collection.
- **Citations can miss:** one correct answer cited a page that didn't state the fact.
 
Retrieval metrics count only the labelled page. Other pages can support the same answer, so these figures may understate retrieval.
 
Reproduce: `python -m eval.run_eval`
 
## Quickstart
 
```bash
git clone https://github.com/rai-saksham/askmydocs
cd askmydocs
cp .env.example .env        # add a Groq or Gemini key, or use Ollama
docker compose up --build
```
 
The UI is at http://localhost:8501 and the API docs are at http://localhost:8000/docs. The first run downloads models and indexes the documents, which can take several minutes.
 
For Ollama with Docker, set `OLLAMA_BASE_URL=http://host.docker.internal:11434`.
 
**Without Docker** (Python 3.11):
 
```bash
python -m venv .venv
source .venv/bin/activate   # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run ui/streamlit_app.py
```
 
To run the API as well, use `uvicorn app.main:app`. The UI calls it only if `API_URL` is set; otherwise it runs the pipeline itself.
 
**Configuration:** `LLM_PROVIDER` and `LLM_MODEL` choose the LLM, `EMBEDDING_MODEL` and `RERANK_MODEL` choose the local models, and `REFUSAL_THRESHOLD` sets the minimum reranker score.
 
## Design decisions
 
- **Hybrid over vector-only.** Keyword search catches exact names, codes and figures. On this set it raised hit-rate@5 from 0.54 to 0.79.
- **Local embeddings and reranker.** Small models that run on CPU at no API cost.
- **Refusal over guessing.** A gap is better than an invented answer.
- **FastAPI and Streamlit.** A typed API with automatic docs and a simple chat UI, keeping the effort on retrieval.
 
## Limitations and next steps
 
- Text-based PDFs only, with no OCR for scans
- Each question stands alone, with no conversation memory
- The API has one shared index and no user accounts
- **Next:** split multi-part questions into sub-queries, test `TOP_K`, measure faithfulness, add feedback buttons
 
## Tech stack
 
Python 3.11 · LangChain · Chroma · rank-bm25 · sentence-transformers · FastAPI · Streamlit · Docker · pytest · GitHub Actions
 
## Licence
 
The code is MIT licensed. The sample PDFs keep their own licences; see [sample_docs/README.md](sample_docs/README.md).
 