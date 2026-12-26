from langchain.messages import AIMessage, SystemMessage

from src.agent.prompts import AGENT_SYSTEM_PROMPT
from src.agent.state import SupportState
from src.llm import get_llm
from src.tools.support_tools import get_order_status, request_refund, search_policy

TOOLS = [get_order_status, search_policy, request_refund] 

async def agent_node(state: SupportState) -> SupportState:
    model = get_llm().bind_tools(TOOLS)
    system_prompt = AGENT_SYSTEM_PROMPT
    if state.get("order_id"):
        system_prompt = system_prompt + f"\ncustomer's order_id: {state["order_id"]}"
    messages = [SystemMessage(content=system_prompt)] + state["messages"]
    response = await model.ainvoke(messages)
    if response.tool_calls and state["remaining_steps"] <= 2:
        response = AIMessage(content="Sorry, I couldn't finish checking this. Please try again later.")
    return {"messages": [response], "response": response.text}
