"""Policy retrieval and response node."""

from langchain_core.messages import AIMessage

from src.agent.prompts import POLICY_SYSTEM_PROMPT
from src.agent.state import SupportState
from src.tools.vector_store import search_policies


async def policy_node(state: SupportState) -> SupportState:
    """Retrieve policy excerpts and provide a safe baseline response."""
    question = str(state["messages"][-1].content)
    excerpts = await search_policies(question)
    context = "\n\n".join(excerpts) if excerpts else "No matching policy documents were found."
    response = (
        f"{POLICY_SYSTEM_PROMPT}\n\n"
        f"Intent: {state.get('intent', 'general')}\n"
        f"Order context: {state.get('order_context', 'Not checked')}\n"
        f"Policy context: {context}\n\n"
        "I can help with that. I’m checking the available order and policy information; "
        "please share your order number if you have not already."
    )
    return {"policy_context": context, "response": response, "messages": [AIMessage(content=response)]}
