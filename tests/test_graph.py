from langchain_core.messages import HumanMessage

from src.agent.graph import build_graph
from src.agent.prompts import POLICY_SYSTEM_PROMPT


async def test_graph_runs_triage_then_policy(monkeypatch):
    async def fake_search_policies(query: str) -> list[str]:
        return []

    async def fake_triage_node(state: dict) -> dict:
        return {"intent": "refund", "triage_source": "keyword"}

    monkeypatch.setattr("src.agent.nodes.policy.search_policies", fake_search_policies)
    monkeypatch.setattr("src.agent.graph.llm_triage_node", fake_triage_node)
    graph = build_graph()
    result = await graph.ainvoke(
        {"messages": [HumanMessage(content="Can I get a refund?")]},
        {"configurable": {"thread_id": "test-refund"}},
    )
    assert result["intent"] == "refund"
    assert result["triage_source"] == "keyword"
    assert result["response"]
    assert POLICY_SYSTEM_PROMPT not in result["response"]
    assert result["intent"] not in result["response"]


async def test_graph_routes_order_requests_through_lookup(monkeypatch):
    async def fake_order_summary(order_id: str, customer_id: str) -> str | None:
        return None

    async def fake_search_policies(query: str) -> list[str]:
        return []

    async def fake_triage_node(state: dict) -> dict:
            return {"intent": "shipping", "triage_source": "keyword"}

    monkeypatch.setattr("src.agent.nodes.tools.get_order_summary", fake_order_summary)
    monkeypatch.setattr("src.agent.nodes.policy.search_policies", fake_search_policies)
    monkeypatch.setattr("src.agent.graph.llm_triage_node", fake_triage_node)
    graph = build_graph()
    result = await graph.ainvoke(
        {
            "messages": [HumanMessage(content="Where is my shipment?")],
            "order_id": "order-test-not-found",
        },
        {"configurable": {"thread_id": "test-order"}},
    )
    assert "order_context" in result
    assert result["intent"] == "shipping"
    assert result["triage_source"] == "keyword"
