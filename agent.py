from langchain.agents import create_agent
from langchain_core.messages import ToolMessage

from order_tools import get_order, get_return_policy

INSTRUCTIONS = """You answer order status and return eligibility questions for a demo shop.
If a question about an order lacks an ID, ask for the ID. Never infer one.
Use get_order for order-specific facts. If the ID is unknown, ask the user to check it.
For a delivered order's eligibility, look up its category with get_return_policy.
Compare days_since_delivery with the inclusive return window and explain the result.
An undelivered order cannot be returned yet. Do not invent facts or claim to submit a return.
Keep the answer brief."""


def build_agent(model):
    return create_agent(model, tools=[get_order, get_return_policy], system_prompt=INSTRUCTIONS)


async def answer_question(agent, question: str) -> dict:
    result = await agent.ainvoke(
        {"messages": [{"role": "user", "content": question}]},
        config={"recursion_limit": 12},
    )
    messages = result["messages"]
    return {
        "answer": messages[-1].text,
        "tools_used": [msg.name for msg in messages if isinstance(msg, ToolMessage)],
    }
