from langchain_core.tools import tool


# Sample business data.
SALES_DATA = {
    "A": 15000,
    "B": 10000,
    "C": 18000
}


@tool
def get_sales(region: str) -> dict:
    """
    Retrieve sales for a region.

    Valid regions are A, B, and C.
    """

    region = region.upper().strip()

    if region not in SALES_DATA:
        return {
            "error": f"Unknown region: {region}",
            "available_regions": list(SALES_DATA.keys())
        }

    return {
        "region": region,
        "sales": SALES_DATA[region]
    }


@tool
def calculate_difference(
    region_a: str,
    region_b: str
) -> dict:
    """
    Calculate the absolute sales difference between two regions.
    """

    region_a = region_a.upper().strip()
    region_b = region_b.upper().strip()

    if region_a not in SALES_DATA or region_b not in SALES_DATA:
        return {
            "error": "One or both regions are invalid."
        }

    sales_a = SALES_DATA[region_a]
    sales_b = SALES_DATA[region_b]

    difference = sales_a - sales_b

    return {
        "region_a": region_a,
        "region_b": region_b,
        "sales_a": sales_a,
        "sales_b": sales_b,
        "difference": difference,
        "higher_sales_region": (
            region_a if difference > 0
            else region_b if difference < 0
            else "Equal"
        )
    }


@tool
def calculate_percentage_difference(
    region_a: str,
    region_b: str
) -> dict:
    """
    Calculate percentage difference using Region B as baseline.

    Formula:
    ((Sales A - Sales B) / Sales B) * 100
    """

    region_a = region_a.upper().strip()
    region_b = region_b.upper().strip()

    if region_a not in SALES_DATA or region_b not in SALES_DATA:
        return {
            "error": "One or both regions are invalid."
        }

    sales_a = SALES_DATA[region_a]
    sales_b = SALES_DATA[region_b]

    if sales_b == 0:
        return {
            "error": "Cannot calculate percentage with zero baseline."
        }

    percentage = (
        (sales_a - sales_b) / sales_b
    ) * 100

    return {
        "region_a": region_a,
        "region_b": region_b,
        "sales_a": sales_a,
        "sales_b": sales_b,
        "baseline_region": region_b,
        "percentage_difference": round(percentage, 2)
    }