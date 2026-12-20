"""Assembly of the support conversation graph."""

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph

from src.agent.nodes.policy import policy_node
from src.agent.nodes.tools import order_lookup_node
from src.agent.nodes.triage import llm_triage_node
from src.agent.state import SupportState


def _route_after_triage(state: SupportState) -> str:
    return "order_lookup" if state.get("order_id") else "policy"


def build_graph():
    """Build and compile the graph with in-memory conversation checkpointing."""
    builder = StateGraph(SupportState)
    builder.add_node("triage", llm_triage_node)
    builder.add_node("order_lookup", order_lookup_node)
    builder.add_node("policy", policy_node)
    builder.add_edge(START, "triage")
    builder.add_conditional_edges("triage", _route_after_triage)
    builder.add_edge("order_lookup", "policy")
    builder.add_edge("policy", END)
    return builder.compile(checkpointer=MemorySaver())
