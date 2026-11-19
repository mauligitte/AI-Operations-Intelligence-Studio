import unittest
import pandas as pd

from modules.finance.metrics import calculate_financial_metrics


class TestFinancialMetrics(unittest.TestCase):

    def setUp(self):

        self.data = pd.DataFrame({
            "period": ["2025-Q1", "2025-Q2"],
            "revenue": [1250000, 1380000],
            "cost_of_goods_sold": [700000, 760000],
            "operating_expenses": [280000, 295000],
            "interest_expense": [15000, 16000],
            "tax_expense": [51000, 61800]
        })

    # TEST 1: Profit Calculations

    def test_profit_calculations(self):

        result = calculate_financial_metrics(self.data)

        first_row = result.iloc[0]

        self.assertEqual(first_row["gross_profit"], 550000)
        self.assertEqual(first_row["operating_profit"], 270000)
        self.assertEqual(first_row["profit_before_tax"], 255000)
        self.assertEqual(first_row["net_profit"], 204000)

    # TEST 2: Profit Margins

    def test_profit_margins(self):

        result = calculate_financial_metrics(self.data)

        first_row = result.iloc[0]

        self.assertAlmostEqual(
            first_row["gross_margin_pct"], 44.0
        )

        self.assertAlmostEqual(
            first_row["operating_margin_pct"], 21.6
        )

        self.assertAlmostEqual(
            first_row["net_margin_pct"], 16.32
        )

    # TEST 3: Revenue Growth

    def test_revenue_growth(self):

        result = calculate_financial_metrics(self.data)

        self.assertTrue(
            pd.isna(result.iloc[0]["revenue_growth_pct"])
        )

        self.assertAlmostEqual(
            result.iloc[1]["revenue_growth_pct"], 10.4
        )

    # TEST 4: Missing Column Validation

    def test_missing_column_validation(self):

        invalid_data = self.data.drop(columns=["revenue"])

        with self.assertRaises(ValueError):
            calculate_financial_metrics(invalid_data)

    # TEST 5: Invalid Numeric Values

    def test_invalid_numeric_values(self):

        invalid_data = pd.DataFrame({
            "period": ["2025-Q1", "2025-Q2"],
            "revenue": ["invalid", 1380000],
            "cost_of_goods_sold": [700000, 760000],
            "operating_expenses": [280000, 295000],
            "interest_expense": [15000, 16000],
            "tax_expense": [51000, 61800]
        })

        with self.assertRaises(ValueError):
            calculate_financial_metrics(invalid_data)

    # TEST 6: Empty Dataset

    def test_empty_dataset(self):

        empty_data = pd.DataFrame()

        with self.assertRaises(ValueError):
            calculate_financial_metrics(empty_data)


if __name__ == "__main__":
    unittest.main()