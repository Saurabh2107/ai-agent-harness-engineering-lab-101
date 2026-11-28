from tools.sales_tools import (
    get_sales,
    calculate_difference,
    calculate_percentage_difference
)


SALES_TOOLS = [
    get_sales,
    calculate_difference,
    calculate_percentage_difference
]


# Create a name-to-tool lookup.
TOOL_REGISTRY = {
    tool.name: tool
    for tool in SALES_TOOLS
}


# Check for duplicate tool names.
if len(TOOL_REGISTRY) != len(SALES_TOOLS):
    raise ValueError(
        "Duplicate tool names detected in the registry."
    )