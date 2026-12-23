"""State passed between customer-support graph nodes."""

from typing import Annotated, TypedDict

from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages
from langgraph.managed import RemainingSteps


class SupportState(TypedDict, total=False):
    messages: Annotated[list[AnyMessage], add_messages]
    intent: str
    customer_id: str | None
    order_id: str | None
    order_context: str
    policy_context: str
    response: str
    triage_source: str
    remaining_steps: RemainingSteps
