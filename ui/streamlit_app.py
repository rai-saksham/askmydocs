"""Chat UI."""

import os
import sys
import tempfile
import textwrap
import unicodedata
from pathlib import Path

import httpx
import streamlit as st

st.set_page_config(page_title="AskMyDocs", page_icon="📄")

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

EXAMPLES = [
    "What size were the CT images resized to?",
    "Which algorithm performed best for land-cover classification in Gilgit-Baltistan?",
    "Which interpolation methods are used for missing satellite time-series data?",
]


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
        result = call("/load-samples")
    else:
        st.session_state.store = sample_store()
        st.session_state.shared = True
        result = st.session_state.store.documents()
    st.session_state.indexed = True
    st.session_state.uploaded = False
    return result


def upload(files):
    if len(files) > 10:
        raise ValueError("Upload at most 10 files")
    if API:
        result = call("/upload", files=[("files", (f.name, f.getvalue())) for f in files])
    else:
        # Never add a visitor's uploads to the shared sample index
        if st.session_state.get("shared"):
            st.session_state.store = Store(tempfile.mkdtemp())
            st.session_state.shared = False
        result = {f.name: add_pdf(st.session_state.store, f.name, f.getvalue()) for f in files}
    st.session_state.indexed = True
    st.session_state.uploaded = True
    return result


def ask(question):
    if API:
        return call("/ask", json={"question": question})
    return answer(st.session_state.store, question)


def summary(result):
    count = len(result)
    noun = "document" if count == 1 else "documents"
    return f"{count} {noun} · {sum(result.values())} chunks indexed"


def clean(text):
    # NFKC repairs ligatures; then drop unprintable and unreadable characters
    text = unicodedata.normalize("NFKC", text)
    return "".join(
        c for c in text if c.isspace() or (c != "\ufffd" and unicodedata.category(c)[0] != "C")
    )


def show(message):
    with st.chat_message(message["role"]):
        st.write(message["text"])
        for c in message.get("citations", []):
            with st.expander(f"{c['source']}, p.{c['page']}"):
                st.text(textwrap.fill(clean(c["chunk"]), 80))
        if "latency" in message:
            st.caption(f"{message['latency']} ms")


st.title("AskMyDocs")
st.write(
    "Ask questions about PDFs and get answers with page citations. "
    "Try an example below, or upload your own PDFs from the sidebar."
)
st.caption("Don't upload private documents: retrieved text is sent to an external AI service.")

with st.sidebar:
    files = st.file_uploader("PDFs", type="pdf", accept_multiple_files=True)
    try:
        if st.button("Index uploads") and files:
            with st.spinner("Indexing"):
                st.success(summary(upload(files)))
        if st.button("Load sample docs"):
            with st.spinner("Indexing. The first time can take a few minutes."):
                st.success(summary(samples()))
    except Exception as exc:
        st.error(str(exc))

messages = st.session_state.setdefault("messages", [])
for message in messages:
    show(message)

question = st.chat_input("Ask about your documents")
examples = st.empty()
if not messages and not st.session_state.get("uploaded"):
    with examples.container():
        st.write("**Example questions about the sample documents:**")
        for example in EXAMPLES:
            if st.button(example):
                question = example

if question:
    examples.empty()
    messages.append({"role": "user", "text": question})
    show(messages[-1])
    try:
        if not st.session_state.get("indexed"):
            with st.spinner("Loading sample documents. The first time can take a few minutes."):
                samples()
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
