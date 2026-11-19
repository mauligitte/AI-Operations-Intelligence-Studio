import pandas as pd


REQUIRED_COLUMNS = [
    "period",
    "revenue",
    "cost_of_goods_sold",
    "operating_expenses",
    "interest_expense",
    "tax_expense",
]


def calculate_financial_metrics(data: pd.DataFrame) -> pd.DataFrame:

    if data.empty:
        raise ValueError("The uploaded dataset is empty.")

    missing_columns = [
        column
        for column in REQUIRED_COLUMNS
        if column not in data.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    result = data.copy()

    numeric_columns = [
        "revenue",
        "cost_of_goods_sold",
        "operating_expenses",
        "interest_expense",
        "tax_expense",
    ]

    for column in numeric_columns:

        result[column] = pd.to_numeric(
            result[column],
            errors="coerce"
        )

        if result[column].isna().any():
            raise ValueError(
                f"Invalid numerical values found in {column}."
            )

    # Profit calculations

    result["gross_profit"] = (
        result["revenue"]
        - result["cost_of_goods_sold"]
    )

    result["operating_profit"] = (
        result["gross_profit"]
        - result["operating_expenses"]
    )

    result["profit_before_tax"] = (
        result["operating_profit"]
        - result["interest_expense"]
    )

    result["net_profit"] = (
        result["profit_before_tax"]
        - result["tax_expense"]
    )

    # Profit margins

    safe_revenue = result["revenue"].where(
        result["revenue"] != 0
    )

    result["gross_margin_pct"] = (
        result["gross_profit"] / safe_revenue
    ) * 100

    result["operating_margin_pct"] = (
        result["operating_profit"] / safe_revenue
    ) * 100

    result["net_margin_pct"] = (
        result["net_profit"] / safe_revenue
    ) * 100

    # Revenue growth compared with previous row

    result["revenue_growth_pct"] = (
        result["revenue"].pct_change(fill_method=None) * 100
    )

    return result