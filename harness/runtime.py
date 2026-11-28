from harness.context import build_initial_context
from harness.policy_engine import get_allowed_tools
from agent.graph import build_agent_graph


def run_agent(user_input, config):
    """
    Execute the agent using the configured harness.
    """

    # 1. Apply the tool policy.
    allowed_tools = get_allowed_tools(config)

    # 2. Build the LangGraph workflow.
    graph = build_agent_graph(
        config=config,
        allowed_tools=allowed_tools
    )

    # 3. Build the initial conversation state.
    initial_state = build_initial_context(user_input)

    # 4. Configure LangGraph execution limits.
    graph_config = {
        "recursion_limit": config["runtime"]["recursion_limit"]
    }

    # 5. Execute the graph.
    result = graph.invoke(
        initial_state,
        config=graph_config
    )

    # 6. Extract the final response.
    final_message = result["messages"][-1]

    return final_message.content