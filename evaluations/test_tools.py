from tools.sales_tools import (
    get_sales,
    calculate_difference,
    calculate_percentage_difference
)


def test_get_sales():
    result = get_sales.invoke({"region": "A"})

    assert result["region"] == "A"
    assert result["sales"] == 15000


def test_get_sales_case_insensitive():
    result = get_sales.invoke({"region": "a"})

    assert result["sales"] == 15000


def test_calculate_difference():
    result = calculate_difference.invoke({
        "region_a": "A",
        "region_b": "B"
    })

    assert result["difference"] == 5000
    assert result["higher_sales_region"] == "A"


def test_calculate_percentage_difference():
    result = calculate_percentage_difference.invoke({
        "region_a": "C",
        "region_b": "B"
    })

    assert result["percentage_difference"] == 80.0


def test_invalid_region():
    result = get_sales.invoke({"region": "Z"})

    assert "error" in result