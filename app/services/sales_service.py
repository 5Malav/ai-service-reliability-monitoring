import os

SALES_DATA = [
    {"product": "Laptop", "region": "North", "units_sold": 10, "unit_price": 1200.0},
    {"product": "Laptop", "region": "South", "units_sold": 8, "unit_price": 1200.0},
    {"product": "Monitor", "region": "North", "units_sold": 15, "unit_price": 300.0},
    {"product": "Monitor", "region": "South", "units_sold": 20, "unit_price": 300.0},
    {"product": "Keyboard", "region": "North", "units_sold": 40, "unit_price": 50.0},
    {"product": "Keyboard", "region": "South", "units_sold": 35, "unit_price": 50.0},
]


class SalesServiceError(Exception):
    """Raised when sales data cannot be read."""


def check_sales_data_available() -> None:
    if os.getenv("SIMULATE_SALES_OUTAGE") == "true":
        raise SalesServiceError("Sales data source is unavailable")


def calculate_revenue(sale: dict) -> float:
    return sale["units_sold"] * sale["unit_price"]


def get_total_sales() -> float:
    check_sales_data_available()
    total = 0.0
    for sale in SALES_DATA:
        total += calculate_revenue(sale)
    return total


def get_revenue_by_product() -> dict[str, float]:
    check_sales_data_available()
    revenue_by_product: dict[str, float] = {}
    for sale in SALES_DATA:
        product = sale["product"]
        revenue_by_product[product] = revenue_by_product.get(product, 0.0) + calculate_revenue(sale)
    return revenue_by_product


def get_top_product() -> tuple[str, float]:
    revenue_by_product = get_revenue_by_product()
    top_product = ""
    top_revenue = 0.0
    for product, revenue in revenue_by_product.items():
        if revenue > top_revenue:
            top_product = product
            top_revenue = revenue
    return top_product, top_revenue


def get_sales_report() -> dict:
    top_product, top_revenue = get_top_product()
    return {
        "total_sales": get_total_sales(),
        "revenue_by_product": get_revenue_by_product(),
        "top_product": top_product,
        "top_product_revenue": top_revenue,
    }