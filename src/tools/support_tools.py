from langchain.tools import ToolRuntime, tool

from src.tools.database import get_order_summary
from src.tools.vector_store import search_policies


@tool
async def get_order_status(order_id: str, runtime: ToolRuntime) -> str:
    """Get the current status of a customer's order.

    Use this when the customer asks about their order, its status, shipping, or delivery.
    The order_id looks like 'order-1001'.
    """
    summary = await get_order_summary(order_id, runtime.state.get("customer_id"))
    return summary if summary else "No order found with this ID please check your Order ID"

@tool
async def search_policy(message: str) -> str:
    """Get the policy for user's query.
    
    Use this when the customer wants to ask about the policy of the store, 
    whether it's a shipping policy or refund policy
    """
    policy = await search_policies(message)
    return "\n\n".join(policy) if policy else "No policy found. Please specify what you are asking about."