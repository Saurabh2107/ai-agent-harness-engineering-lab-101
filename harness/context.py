from langchain_core.messages import (
    HumanMessage,
    SystemMessage
)

from agent.prompts import SYSTEM_PROMPT


def build_initial_context(user_input):
    """
    Build the initial message context for the agent.
    """

    return {
        "messages": [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=user_input)
        ],
        "llm_calls": 0
    }