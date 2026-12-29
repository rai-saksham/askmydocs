"""Terminal chat: python -m app.cli"""
from app.qa import answer
from app.service import load_samples
from app.store import Store

store = Store()
print(load_samples(store))
while question := input("\nQuestion (Enter to quit): ").strip():
    print(answer(store, question)["answer"])