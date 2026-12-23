from langchain_core.messages import AIMessage, HumanMessage

from src.agent.graph import build_graph


class FakeModel:
    def __init__(self, tool_name: str, args: dict):
        self.tool_call = {"name": tool_name, "args": args, "id": "call-1"}

    def bind_tools(self, tools):
        return self

    async def ainvoke(self, messages):
        if messages[-1].type == "tool":
            return AIMessage(content="Final answer")
        return AIMessage(content="", tool_calls=[self.tool_call])

async def test_refund_question_calls_policy_tool(monkeypatch):
    async def fake_search_policies(query: str) -> list[str]:
        return ["Refunds take 14 days"]

    async def fake_triage_node(state: dict) -> dict:
        return {"intent": "refund", "triage_source": "keyword"}

    monkeypatch.setattr(
    "src.agent.nodes.agent.get_llm",
    lambda: FakeModel("search_policy", {"message": "refund"}),
    )
    monkeypatch.setattr("src.tools.support_tools.search_policies", fake_search_policies)
    monkeypatch.setattr("src.agent.graph.llm_triage_node", fake_triage_node)
    graph = build_graph()
    result = await graph.ainvoke(
        {"messages": [HumanMessage(content="Can I get a refund?")]},
        {"configurable": {"thread_id": "test-refund"}},
    )
    assert result["intent"] == "refund"
    assert result["triage_source"] == "keyword"
    types = [message.type for message in result["messages"]]
    assert types == ["human", "ai", "tool", "ai"]
    assert result["messages"][2].content == "Refunds take 14 days"
    assert result["response"] == "Final answer"


async def test_order_question_calls_order_tool(monkeypatch):
    async def fake_order_summary(order_id: str, customer_id: str) -> str | None:
        return "shipped"

    async def fake_triage_node(state: dict) -> dict:
            return {"intent": "shipping", "triage_source": "keyword"}

    monkeypatch.setattr(
        "src.agent.nodes.agent.get_llm",
        lambda: FakeModel("get_order_status", {"order_id": "order-1001"}),
        )
    monkeypatch.setattr("src.tools.support_tools.get_order_summary", fake_order_summary)
    monkeypatch.setattr("src.agent.graph.llm_triage_node", fake_triage_node)
    graph = build_graph()
    result = await graph.ainvoke(
        {
            "messages": [HumanMessage(content="Where is my shipment?")],
            "order_id": "order-1001",
            "customer_id": "user-001"
        },
        {"configurable": {"thread_id": "test-order"}},
    )
    assert result["intent"] == "shipping"
    assert result["triage_source"] == "keyword"
    types = [message.type for message in result["messages"]]
    assert types == ["human", "ai", "tool", "ai"]
    assert result["messages"][2].content == "shipped"
    assert result["response"] == "Final answer"
