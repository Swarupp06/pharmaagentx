# backend/app/agent/agent.py

from langchain.agents import initialize_agent, AgentType
from langchain.agents import AgentExecutor

from backend.app.agent.llm_factory import get_llm
from backend.app.agent.tools import (
    check_inventory_tool,
    create_order_tool,
    proactive_refill_tool
)

from backend.app.agent.prompt_loader import get_main_agent_prompt
from langfuse.langchain import CallbackHandler


# =====================================
# Attach Langfuse Callback (NEW SDK)
# =====================================

langfuse_handler = CallbackHandler()


# =====================================
# Load LLM
# =====================================

llm = get_llm()


# =====================================
# Register Tools
# =====================================

tools = [
    check_inventory_tool,
    create_order_tool,
    proactive_refill_tool
]


# =====================================
# LOAD PROMPT
# =====================================

SYSTEM_PREFIX = get_main_agent_prompt()


# =====================================
# Create Structured Agent
# =====================================

base_agent = initialize_agent(
    tools=tools,
    llm=llm,
    agent=AgentType.STRUCTURED_CHAT_ZERO_SHOT_REACT_DESCRIPTION,
    verbose=True,
    agent_kwargs={
        "system_message": SYSTEM_PREFIX
    },
    callbacks=[langfuse_handler]  # 🔥 attach callback here
)


# =====================================
# Stability Executor
# =====================================

agent = AgentExecutor.from_agent_and_tools(
    agent=base_agent.agent,
    tools=tools,
    verbose=True,
    handle_parsing_errors=True,
    max_iterations=3,
    early_stopping_method="generate",
    callbacks=[langfuse_handler]  # 🔥 attach here also
)


# =====================================
# Public invoke function
# =====================================

def run_agent(user_input: str):
    response = agent.invoke(
        {"input": user_input},
        config={"callbacks": [langfuse_handler]}  # 🔥 ensure trace capture
    )

    return response["output"]