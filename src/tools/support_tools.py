import logging

from langchain.tools import ToolRuntime, tool

from src.tools.database import create_refund_request, get_order_summary
from src.tools.policy_store import search_chunks

logger = logging.getLogger(__name__)

@tool
async def get_order_status(order_id: str, runtime: ToolRuntime) -> str:
    """Get the current status of a customer's order.

    Use this when the customer asks about their order, its status, shipping, or delivery.
    The order_id looks like 'order-1001'.
    """
    try:
        summary = await get_order_summary(order_id, runtime.state.get("customer_id"))
    except Exception:
        logger.exception("Error while getting the order status from the database")
        return "Order lookup is temporarily unavailable. Do not guess the order status. Apologise and ask the customer to try again later."
    return summary if summary else "No order found with this ID please check your Order ID"

@tool
async def search_policy(message: str) -> str:
    """Get the policy for user's query.
    
    Use this when the customer wants to ask about the policy of the store, 
    whether it's a shipping policy, or refund policy or warranty policy
    """
    try:
        chunks = await search_chunks(message)
    except Exception:
        logger.exception("Error while getting the specific policy for customer's question")
        return "Policy service is temporarily unavailable. Do not guess the policy. Apologise and ask the customer to try again later."
    return "\n\n".join([f"Source: {chunk.source}, section: {chunk.section}\n{chunk.content}" for chunk in chunks]) if chunks else "No policy found. Please specify what you are asking about."

@tool
async def request_refund(order_id: str, reason: str, runtime: ToolRuntime) -> str:
    """
    Save a refund request for a customer's order. A person reviews it later.
    Use this only when the customer clearly asks for a refund for a specific order.
    Do not use this for questions about the refund policy. Use search_policy for those.
    If the order ID or the reason is missing, ask the customer first. Never make them up.
    The order_id looks like 'order-1001'. The reason is a short summary in the customer's words.
    """
    try:
        status = await create_refund_request(order_id, runtime.state.get("customer_id"), reason)
    except Exception:
        logger.exception("Error while requesting a refund")
        return "The refund service is unavailable now. tell the customer that No request refund has been made, try again later."
    return f"Refund request saved. Status: {status}. A person will review it. No money is refunded yet, so do not say that it is." if status else "No order was found by this order id. Try again with your order id."