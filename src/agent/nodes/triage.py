"""Customer intent classification node."""

import logging

from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage

from src.agent.prompts import TRIAGE_SYSTEM_PROMPT
from src.agent.schemas import TriageResult
from src.agent.state import SupportState
from src.llm import get_llm

logger = logging.getLogger(__name__)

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
    return {"intent": intent, "triage_source": "keyword"}

def llm_triage_node(state: SupportState) -> SupportState:
    """Classify the customer intent using LLM. Retries once and then fallback to triage_node when llm is not available."""
    try:
        model = get_llm().with_structured_output(TriageResult, include_raw=True)
    except Exception:
        logger.exception("Configuration error in model initialization ")
        return triage_node(state)
    
    user_message = _message_text(state["messages"][-1])
    messages = [
        SystemMessage(content=TRIAGE_SYSTEM_PROMPT),
        HumanMessage(content=user_message)
    ]
    for attempt in range(2):
        try:
            response = model.invoke(messages)
            if response["parsing_error"] is None:
                intent = response["parsed"].intent
                return {"intent": intent, "triage_source": "llm"}
            logger.warning(f"Invalid output, attempt {attempt+1} - parsing error: {response["parsing_error"]}")
        except Exception:
            logger.exception(f"llm call failed, attempt {attempt+1}")
    logger.warning("falling back to keyword triage")
    return triage_node(state)