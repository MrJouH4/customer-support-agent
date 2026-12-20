"""Policy retrieval and response node."""

from langchain_core.messages import AIMessage

from src.agent.state import SupportState
from src.tools.vector_store import search_policies


async def policy_node(state: SupportState) -> SupportState:
    """Retrieve policy excerpts and provide a safe baseline response."""
    question = str(state["messages"][-1].content)
    excerpts = await search_policies(question)
    context = "\n\n".join(excerpts) if excerpts else "No matching policy documents were found."
    response = (
        "I can help with that. I’m checking the available order and policy information; "
        "please share your order number if you have not already."
    )
    return {"policy_context": context, "response": response, "messages": [AIMessage(content=response)]}
