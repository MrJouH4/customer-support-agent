"""Assembly of the support conversation graph."""

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import START, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from src.agent.nodes.agent import TOOLS, agent_node
from src.agent.nodes.triage import llm_triage_node
from src.agent.state import SupportState


def build_graph():
    """Build and compile the graph with in-memory conversation checkpointing."""
    builder = StateGraph(SupportState)
    builder.add_node("triage", llm_triage_node)
    builder.add_node("agent", agent_node)
    builder.add_node("tools", ToolNode(TOOLS))
    builder.add_edge(START, "triage")
    builder.add_edge("triage", "agent")
    builder.add_conditional_edges("agent", tools_condition)
    builder.add_edge("tools", "agent")
    return builder.compile(checkpointer=MemorySaver()).with_config(recursion_limit=10)
