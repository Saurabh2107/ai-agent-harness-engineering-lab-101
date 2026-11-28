from tools.registry import SALES_TOOLS, TOOL_REGISTRY


def get_allowed_tools(config):
    """
    Return only the tools permitted by harness.toml.
    """

    security_config = config["security"]
    tools_config = config["tools"]

    allowlist_enabled = security_config[
        "tool_allowlist_enabled"
    ]

    if not allowlist_enabled:
        return SALES_TOOLS

    allowed_names = set(tools_config["allowed_tools"])

    unknown_tools = allowed_names - set(TOOL_REGISTRY.keys())

    if unknown_tools:
        raise ValueError(
            f"Unknown tools in harness.toml: {unknown_tools}"
        )

    permitted_tools = [
        tool
        for tool in SALES_TOOLS
        if tool.name in allowed_names
    ]

    if not permitted_tools:
        raise ValueError(
            "No permitted tools are available to the agent."
        )

    return permitted_tools