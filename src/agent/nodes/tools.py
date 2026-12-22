"""Order-history lookup graph node."""

from src.agent.state import SupportState
from src.tools.database import get_order_summary


async def order_lookup_node(state: SupportState) -> SupportState:
    """Load order details when an order ID was provided."""
    order_id = state.get("order_id")
    if not order_id:
        return {"order_context": "No order ID was provided."}
    summary = await get_order_summary(order_id, state.get("customer_id"))
    return {"order_context": summary or "No matching order was found."}
