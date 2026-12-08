"""API tests with retrieval and the LLM replaced by fakes, so no database,
model download or API key is needed (this is what runs in CI)."""
from fastapi.testclient import TestClient

import rag.api as api

FAKE_HITS = [
    {"source": "HDFS_2k.log", "doc_type": "log", "chunk_index": 0,
     "content": "WARN dfs.DataNode$DataXceiver: Got exception while serving blk_1", "score": 0.82},
]


def make_client(monkeypatch, hits=FAKE_HITS):
    calls = {}

    def fake_retrieve(question, k, doc_type):
        calls.update(question=question, k=k, doc_type=doc_type)
        return hits

    monkeypatch.setattr(api, "retrieve", fake_retrieve)
    monkeypatch.setattr(api, "answer", lambda q, h: f"answer from {len(h)} sources [1]")
    return TestClient(api.app), calls


def test_health():
    assert TestClient(api.app).get("/health").json() == {"status": "ok"}


def test_ask_returns_answer_and_sources(monkeypatch):
    client, calls = make_client(monkeypatch)
    res = client.post("/ask", json={"question": "Why does serving a block fail?", "doc_type": "log"})
    assert res.status_code == 200
    body = res.json()
    assert body["answer"] == "answer from 1 sources [1]"
    assert body["sources"][0]["source"] == "HDFS_2k.log"
    assert calls == {"question": "Why does serving a block fail?", "k": 5, "doc_type": "log"}


def test_ask_rejects_unknown_doc_type(monkeypatch):
    client, _ = make_client(monkeypatch)
    res = client.post("/ask", json={"question": "anything here", "doc_type": "pdf"})
    assert res.status_code == 422


def test_ask_rejects_too_short_question(monkeypatch):
    client, _ = make_client(monkeypatch)
    assert client.post("/ask", json={"question": "hi"}).status_code == 422
