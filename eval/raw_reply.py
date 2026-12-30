import tempfile
from types import SimpleNamespace

from app.llm import get_llm
from app.qa import answer
from app.service import load_samples
from app.store import Store

real = get_llm()


def invoke(messages):
    reply = real.invoke(messages)
    print("RAW:", reply.text)
    return reply


store = Store(tempfile.mkdtemp())
load_samples(store)
for q in [
    "How many sample points were used for land-cover classification, and what proportion "
    "was allocated to training and validation?",
]:
    print("\nQ:", q)
    print("FINAL:", answer(store, q, llm=SimpleNamespace(invoke=invoke))["answer"])
