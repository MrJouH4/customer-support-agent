from langchain_core.messages import AIMessage, HumanMessage

from src.agent.graph import build_graph
from src.tools.chunking import PolicyChunk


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
    async def fake_search_chunks(query: str) -> list[PolicyChunk]:
        fake_chunk = PolicyChunk(source="refunds.en.md", policy_type="refunds", language="en", section="Return window", content="Refunds take 14 days")
        return [fake_chunk]

    async def fake_triage_node(state: dict) -> dict:
        return {"intent": "refund", "triage_source": "keyword"}

    monkeypatch.setattr(
    "src.agent.nodes.agent.get_llm",
    lambda: FakeModel("search_policy", {"message": "refund"}),
    )
    monkeypatch.setattr("src.tools.support_tools.search_chunks", fake_search_chunks)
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
    assert "Refunds take 14 days" in result["messages"][2].content
    assert "refunds.en.md" in result["messages"][2].content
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


async def test_refund_request_is_saved_for_the_customer(monkeypatch):
    calls = []

    async def fake_create_refund_request(order_id: str, customer_id: str, reason: str) -> str | None:
        calls.append((order_id, customer_id, reason))
        return "pending"

    async def fake_triage_node(state: dict) -> dict:
        return {"intent": "refund", "triage_source": "keyword"}

    monkeypatch.setattr(
    "src.agent.nodes.agent.get_llm",
    lambda: FakeModel("request_refund", {"order_id": "order-1001", "reason": "broken"}),
    )
    monkeypatch.setattr("src.tools.support_tools.create_refund_request", fake_create_refund_request)
    monkeypatch.setattr("src.agent.graph.llm_triage_node", fake_triage_node)
    graph = build_graph()
    result = await graph.ainvoke(
        {
            "messages": [HumanMessage(content="I want a refund, it arrived broken.")],
            "order_id": "order-1001",
            "customer_id": "user-001"
        },
        {"configurable": {"thread_id": "test-refund-request"}},
    )
    assert result["intent"] == "refund"
    assert result["triage_source"] == "keyword"
    types = [message.type for message in result["messages"]]
    assert types == ["human", "ai", "tool", "ai"]
    assert "Refund request saved" in result["messages"][2].content
    assert calls == [("order-1001", "user-001", "broken")]


async def test_refund_request_for_unknown_order(monkeypatch):

    async def fake_create_refund_request(order_id: str, customer_id: str, reason: str) -> str | None:
        return None

    async def fake_triage_node(state: dict) -> dict:
        return {"intent": "refund", "triage_source": "keyword"}

    monkeypatch.setattr(
    "src.agent.nodes.agent.get_llm",
    lambda: FakeModel("request_refund", {"order_id": "order-1001", "reason": "broken"}),
    )
    monkeypatch.setattr("src.tools.support_tools.create_refund_request", fake_create_refund_request)
    monkeypatch.setattr("src.agent.graph.llm_triage_node", fake_triage_node)
    graph = build_graph()
    result = await graph.ainvoke(
        {
            "messages": [HumanMessage(content="I want a refund, it arrived broken.")],
            "order_id": "order-1001",
            "customer_id": "user-001"
        },
        {"configurable": {"thread_id": "test-refund-unknown"}},
    )
    assert result["intent"] == "refund"
    assert result["triage_source"] == "keyword"
    types = [message.type for message in result["messages"]]
    assert types == ["human", "ai", "tool", "ai"]
    assert "No order was found" in result["messages"][2].content


async def test_refund_request_when_database_is_down(monkeypatch):

    async def fake_create_refund_request(order_id: str, customer_id: str, reason: str) -> str | None:
        raise RuntimeError("database is down")

    async def fake_triage_node(state: dict) -> dict:
        return {"intent": "refund", "triage_source": "keyword"}

    monkeypatch.setattr(
    "src.agent.nodes.agent.get_llm",
    lambda: FakeModel("request_refund", {"order_id": "order-1001", "reason": "broken"}),
    )
    monkeypatch.setattr("src.tools.support_tools.create_refund_request", fake_create_refund_request)
    monkeypatch.setattr("src.agent.graph.llm_triage_node", fake_triage_node)
    graph = build_graph()
    result = await graph.ainvoke(
        {
            "messages": [HumanMessage(content="I want a refund, it arrived broken.")],
            "order_id": "order-1001",
            "customer_id": "user-001"
        },
        {"configurable": {"thread_id": "test-refund-down"}},
    )
    assert result["intent"] == "refund"
    assert result["triage_source"] == "keyword"
    types = [message.type for message in result["messages"]]
    assert types == ["human", "ai", "tool", "ai"]
    assert "unavailable" in result["messages"][2].content
    assert "Refund request saved" not in result["messages"][2].content