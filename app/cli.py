"""Terminal chat: python -m app.cli"""

from app import config
from app.qa import answer
from app.service import add_pdf
from app.store import Store

store = Store()
indexed = store.documents()
for path in config.SAMPLE_DIR.glob("*.pdf"):
    if path.name not in indexed:
        print("Indexing", path.name, add_pdf(store, path.name, path.read_bytes()))
print(store.documents())

while question := input("\nQuestion (Enter to quit): ").strip():
    result = answer(store, question)
    print(result["answer"])
    for c in result["citations"]:
        print(f"  - {c['source']}, p.{c['page']}")
    print(f"  ({result['latency_ms']} ms)")
