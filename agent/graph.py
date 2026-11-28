from langchain_openai import ChatOpenAI
from langchain_core.messages import AIMessage
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode

from agent.state import AgentState


def build_agent_graph(config, allowed_tools):
    """
    Build a ReAct-style agent graph.
    """

    agent_config = config["agent"]

    # Explicitly pass the API key loaded by harness/loader.py.
    llm = ChatOpenAI(
        model=agent_config["model"],
        temperature=agent_config["temperature"],
        api_key=config["api_key"]
    )

    # Give the model access only to permitted tools.
    llm_with_tools = llm.bind_tools(
        allowed_tools,
        parallel_tool_calls=False
    )

    max_iterations = agent_config["max_iterations"]

    # -------------------------------------------------
    # Node 1: Agent
    # -------------------------------------------------

    def agent_node(state: AgentState):
        response = llm_with_tools.invoke(
            state["messages"]
        )

        return {
            "messages": [response],
            "llm_calls": state["llm_calls"] + 1
        }

    # -------------------------------------------------
    # Node 2: Routing logic
    # -------------------------------------------------

    def route_after_agent(state: AgentState):
        last_message = state["messages"][-1]

        # If the model has requested a tool:
        if isinstance(last_message, AIMessage) and last_message.tool_calls:

            # Do not execute another tool cycle after the limit.
            if state["llm_calls"] >= max_iterations:
                return "limit"

            return "tools"

        # No tool call means the agent has completed its turn.
        return END

    # -------------------------------------------------
    # Node 3: Iteration limit handler
    # -------------------------------------------------

    def limit_node(state: AgentState):
        return {
            "messages": [
                AIMessage(
                    content=(
                        "I reached the maximum number of reasoning "
                        "iterations configured for this request. "
                        "Please simplify the question or try again."
                    )
                )
            ]
        }

    # -------------------------------------------------
    # Build the graph
    # -------------------------------------------------

    workflow = StateGraph(AgentState)

    workflow.add_node("agent", agent_node)
    workflow.add_node("tools", ToolNode(allowed_tools))
    workflow.add_node("limit", limit_node)

    workflow.add_edge(START, "agent")

    workflow.add_conditional_edges(
        "agent",
        route_after_agent,
        {
            "tools": "tools",
            "limit": "limit",
            END: END
        }
    )

    # After tool execution, send the results back to the agent.
    workflow.add_edge("tools", "agent")

    workflow.add_edge("limit", END)

    return workflow.compile()