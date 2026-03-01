from backend.app.agent.llm_factory import get_llm
from langchain.agents import initialize_agent, AgentType
from backend.app.agent.tools import (
    check_inventory_tool,
    create_order_tool
)


def get_ordering_agent():
    llm = get_llm()

    tools = [
        check_inventory_tool,
        create_order_tool
    ]

    agent = initialize_agent(
    tools,
    llm,
    agent=AgentType.STRUCTURED_CHAT_ZERO_SHOT_REACT_DESCRIPTION,
    verbose=True,
    max_iterations=3,
    early_stopping_method="generate"
    )

    return agent