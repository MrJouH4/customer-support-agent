from langchain_core.messages import HumanMessage

from src.agent.graph import build_graph


async def test_graph_classifies_refund_request(monkeypatch):
    async def fake_search_policies(query: str) -> list[str]:
        return []

    monkeypatch.setattr("src.agent.nodes.policy.search_policies", fake_search_policies)
    graph = build_graph()
    result = await graph.ainvoke(
        {"messages": [HumanMessage(content="Can I get a refund?")]},
        {"configurable": {"thread_id": "test-refund"}},
    )
    assert result["intent"] == "refund"
    assert result["response"]


async def test_graph_routes_order_requests_through_lookup(monkeypatch):
    async def fake_order_summary(order_id: str) -> str | None:
        return None

    async def fake_search_policies(query: str) -> list[str]:
        return []

    monkeypatch.setattr("src.agent.nodes.tools.get_order_summary", fake_order_summary)
    monkeypatch.setattr("src.agent.nodes.policy.search_policies", fake_search_policies)
    graph = build_graph()
    result = await graph.ainvoke(
        {
            "messages": [HumanMessage(content="Where is my shipment?")],
            "order_id": "order-test-not-found",
        },
        {"configurable": {"thread_id": "test-order"}},
    )
    assert "order_context" in result
