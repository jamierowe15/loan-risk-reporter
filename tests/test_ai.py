# SPDX-License-Identifier: MIT
import json

from loan_risk.ai import agent, evals, guardrails, narrative


class FakeLLM:
    """Scripted model: first asks for a tool, then answers from its result."""

    model = "fake/model"

    def __init__(self, final: str | None = None):
        self.calls = 0
        self.final = final

    def available(self):
        return True

    def chat(self, messages, tools=None):
        self.calls += 1
        if tools and self.calls == 1:
            return {
                "role": "assistant",
                "content": None,
                "tool_calls": [
                    {
                        "id": "c1",
                        "type": "function",
                        "function": {"name": "get_portfolio_summary", "arguments": "{}"},
                    }
                ],
            }
        if tools:
            summary = json.loads(messages[-1]["content"])
            return {
                "role": "assistant",
                "content": self.final
                or f"Expected loss is ${summary['total_expected_loss']:,.0f}.",
            }
        return {"role": "assistant", "content": self.final or "All good."}


def test_rules_narrative_passes_its_own_guardrails(report):
    text = narrative.rules_narrative(report)
    assert guardrails.check(text, narrative.compact(report)).ok


def test_guardrails_catch_invented_numbers_and_ids(report):
    v = guardrails.check("Expected loss is $123,456,789 led by loan L77777.", report)
    assert not v.ok and len(v.problems) == 2


def test_guardrails_banned_phrases(report):
    assert not guardrails.check("This portfolio is risk-free.", report).ok


def test_agent_uses_tools_with_llm(report):
    out = agent.ask("total loss?", report, FakeLLM())
    assert out["source"] == "llm" and out["trace"][0]["tool"] == "get_portfolio_summary"


def test_agent_falls_back_when_llm_hallucinates(report):
    out = agent.ask("total loss?", report, FakeLLM(final="Loss is $1,000,000,000,000."))
    assert out["source"] == "rules"


def test_narrative_rejects_ungrounded_llm_text(report):
    out = narrative.generate(report, FakeLLM(final="Loss is $999,999,999 at loan L55555."))
    assert out["source"] == "rules" and out["guardrails"]


def test_planner_picks_expected_tools():
    assert agent.plan("any concentration breach?")[0][0] == "get_exceptions"
    assert agent.plan("hello")[0][0] == "get_portfolio_summary"


def test_eval_suite_offline(report):
    result = evals.run(report)
    assert result["passed"] == result["total"]


def _reply(status: int, text: str, url: str = "https://models.github.ai/x"):
    import httpx

    return httpx.Response(status, text=text, request=httpx.Request("POST", url))


def test_llm_client_follows_redirects_and_explains_bad_replies(monkeypatch):
    import httpx

    from loan_risk.ai.client import LLMClient, LLMUnavailable

    seen: dict = {}

    def fake_post(url, **kwargs):
        seen.update(kwargs)
        return _reply(200, "")

    monkeypatch.setenv("LLM_DISABLED", "0")
    monkeypatch.setattr(httpx, "post", fake_post)
    client = LLMClient(token="t", model="openai/gpt-4.1-mini")
    try:
        client.chat([{"role": "user", "content": "hi"}])
        raise AssertionError("expected LLMUnavailable")
    except LLMUnavailable as exc:
        assert "HTTP 200" in str(exc) and "empty body" in str(exc)
    assert seen["follow_redirects"] is True


def test_llm_client_reads_a_normal_reply(monkeypatch):
    import httpx

    from loan_risk.ai.client import LLMClient

    body = json.dumps({"choices": [{"message": {"role": "assistant", "content": "ok"}}]})
    monkeypatch.setenv("LLM_DISABLED", "0")
    monkeypatch.setattr(httpx, "post", lambda url, **kw: _reply(200, body))
    assert LLMClient(token="t", model="m").chat([])["content"] == "ok"
