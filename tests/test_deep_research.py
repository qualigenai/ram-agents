from types import SimpleNamespace

from fastapi.testclient import TestClient

from agents.deep_research.api import app
from agents.deep_research.graph import Plan, build_graph, check_citations


class FakeLLM:
    def with_structured_output(self, _):
        return SimpleNamespace(invoke=lambda p: Plan(queries=["a", "b", "c"]))

    def invoke(self, prompt):
        return SimpleNamespace(content="finding [1]")


def test_report_has_sources():
    hits = lambda q: [{"url": f"https://example.com/{q}", "snippet": "text", "title": q}]
    out = build_graph(FakeLLM(), hits, lambda u: "").invoke({"question": "test?"})
    assert len(out["sources"]) == 3
    assert "## Sources" in out["report"]


def test_no_results():
    out = build_graph(FakeLLM(), lambda q: [], lambda u: "").invoke({"question": "test?"})
    assert out["report"].startswith("No sources found")


def test_api_rejects_bad_key(monkeypatch):
    monkeypatch.setenv("API_KEY", "right")
    r = TestClient(app).post("/research", json={"question": "hello there"},
                             headers={"x-api-key": "wrong"})
    assert r.status_code == 401

def test_citation_check():
    result = check_citations("a [1] b [2, 3] c [9]", total=4)
    assert "Unused sources: 4" in result
    assert "Invalid citations: 9" in result
