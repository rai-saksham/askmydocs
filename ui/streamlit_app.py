"""Chat UI."""

import os
import sys
import tempfile
from pathlib import Path

import httpx
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
try:
    for key, value in st.secrets.items():
        os.environ.setdefault(key, str(value))
except Exception:
    pass  # no secrets file locally

API = os.getenv("API_URL")
if not API:
    from app.qa import answer
    from app.service import add_pdf, load_samples
    from app.store import Store

    if "store" not in st.session_state:
        st.session_state.store = Store(tempfile.mkdtemp())


def call(path, **kwargs):
    response = httpx.post(f"{API}{path}", timeout=900, **kwargs)
    if response.is_error:
        raise RuntimeError(response.json().get("detail", "Request failed"))
    return response.json()


@st.cache_resource(show_spinner=False)
def sample_store():
    store = Store(tempfile.mkdtemp())
    load_samples(store)
    return store


def samples():
    if API:
        return call("/load-samples")
    st.session_state.store = sample_store()
    st.session_state.shared = True
    return st.session_state.store.documents()


def upload(files):
    if API:
        return call("/upload", files=[("files", (f.name, f.getvalue())) for f in files])
    if len(files) > 10:
        raise ValueError("Upload at most 10 files")
    if st.session_state.get("shared"):
        st.session_state.store = Store(tempfile.mkdtemp())
        st.session_state.shared = False
    return {f.name: add_pdf(st.session_state.store, f.name, f.getvalue()) for f in files}


def ask(question):
    if API:
        return call("/ask", json={"question": question})
    return answer(st.session_state.store, question)


def show(message):
    with st.chat_message(message["role"]):
        st.write(message["text"])
        for c in message.get("citations", []):
            with st.expander(f"{c['source']}, p.{c['page']}"):
                st.text(c["chunk"])
        if "latency" in message:
            st.caption(f"{message['latency']} ms")


st.title("AskMyDocs")
with st.sidebar:
    files = st.file_uploader("PDFs", type="pdf", accept_multiple_files=True)
    try:
        if st.button("Index uploads") and files:
            with st.spinner("Indexing"):
                st.success(upload(files))
        if st.button("Load sample docs"):
            with st.spinner("Indexing"):
                st.success(samples())
    except Exception as exc:
        st.error(str(exc))

messages = st.session_state.setdefault("messages", [])
for message in messages:
    show(message)
if question := st.chat_input("Ask about your documents"):
    messages.append({"role": "user", "text": question})
    show(messages[-1])
    try:
        with st.spinner("Searching"):
            r = ask(question)
        messages.append(
            {
                "role": "assistant",
                "text": r["answer"],
                "citations": r["citations"],
                "latency": r["latency_ms"],
            }
        )
        show(messages[-1])
    except Exception as exc:
        st.error(str(exc))
