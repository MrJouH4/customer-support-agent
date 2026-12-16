"""Customer intent classification node."""

from langchain_core.messages import BaseMessage

from src.agent.state import SupportState

_INTENT_TERMS = {
    "refund": ("refund", "return", "money back", "cancel"),
    "technical": (
        "error",
        "bug",
        "broken",
        "can't",
        "cannot",
        "issue",
        "technical",
        "not working",
        "crash",
    ),
    "shipping": (
        "ship",
        "delivery",
        "tracking",
        "arrive",
        "package",
        "where is my order",
        "order status",
        "dispatch",
    ),
}


def _message_text(message: BaseMessage) -> str:
    content = message.content
    return content if isinstance(content, str) else str(content)


def triage_node(state: SupportState) -> SupportState:
    """Classify a message using a deterministic baseline suitable for local development."""
    text = _message_text(state["messages"][-1]).lower()
    intent = next(
        (category for category, terms in _INTENT_TERMS.items() if any(term in text for term in terms)),
        "general",
    )
    return {"intent": intent}
