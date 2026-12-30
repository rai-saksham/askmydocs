from types import SimpleNamespace

from app.qa import REFUSAL, answer

HIT = {"source": "a.pdf", "page": 1, "text": "Notice is 30 days.", "score": 5.0}


def llm(text):
    return SimpleNamespace(invoke=lambda messages: SimpleNamespace(text=text))


def run(reply):
    return answer(None, "notice?", llm(reply), lambda store, q: [HIT])


def test_valid_citation_is_kept():
    assert run("30 days [a.pdf, p.1]")["citations"]


def test_invented_citation_is_refused():
    assert run("30 days [b.pdf, p.9]")["answer"] == REFUSAL


def test_uncited_answer_is_refused():
    assert run("30 days")["answer"] == REFUSAL
