from langchain_core.messages import HumanMessage

from src.agent.nodes.triage import triage_node


def test_triage_defaults_to_general():
    assert triage_node({"messages": [HumanMessage(content="Hello there")]})["intent"] == "general"


def test_triage_classifies_shipping():
    assert triage_node({"messages": [HumanMessage(content="Where is my package?")]})["intent"] == "shipping"
