import unittest
import pandas as pd

from modules.business.lead_scoring import (
    score_lead,
    score_leads,
)


class TestLeadScoring(unittest.TestCase):

    def test_high_priority_lead(self):
        lead = {
            "budget": "yes",
            "need": "yes",
            "decision_maker": "yes",
            "timeline": "within 3 months",
        }

        result = score_lead(lead)

        self.assertEqual(result["lead_score"], 100)
        self.assertEqual(result["lead_priority"], "High")
        self.assertEqual(result["data_confidence"], "High")

    def test_medium_priority_lead(self):
        lead = {
            "budget": "yes",
            "need": "yes",
            "decision_maker": "no",
            "timeline": "more than 6 months",
        }

        result = score_lead(lead)

        self.assertEqual(result["lead_score"], 55)
        self.assertEqual(result["lead_priority"], "Medium")

    def test_low_priority_lead(self):
        lead = {
            "budget": "no",
            "need": "no",
            "decision_maker": "no",
            "timeline": "more than 6 months",
        }

        result = score_lead(lead)

        self.assertEqual(result["lead_score"], 5)
        self.assertEqual(result["lead_priority"], "Low")

    def test_missing_data(self):
        lead = {
            "budget": "yes",
            "need": None,
            "decision_maker": None,
            "timeline": None,
        }

        result = score_lead(lead)

        self.assertEqual(result["lead_score"], 100)
        self.assertEqual(
            result["lead_priority"],
            "Insufficient data",
        )
        self.assertEqual(result["criteria_available"], 1)
        self.assertEqual(result["criteria_missing"], 3)

    def test_missing_bant_fields_identification(self):
        lead = {
            "budget": "yes",
            "need": None,
            "decision_maker": None,
            "timeline": None,
        }

        result = score_lead(lead)

        self.assertEqual(
            result["missing_bant_fields"],
            ["need", "decision_maker", "timeline"],
        )

    def test_complete_lead_has_no_missing_fields(self):
        lead = {
            "budget": "yes",
            "need": "yes",
            "decision_maker": "yes",
            "timeline": "within 3 months",
        }

        result = score_lead(lead)

        self.assertEqual(
            result["missing_bant_fields"],
            [],
        )

    def test_empty_lead_dataset(self):
        data = pd.DataFrame()

        with self.assertRaises(ValueError):
            score_leads(data)

    def test_missing_columns_are_handled(self):
        data = pd.DataFrame({
            "company": ["ABC Ltd"],
            "budget": ["yes"],
        })

        result = score_leads(data)

        self.assertEqual(
            result.loc[0, "lead_priority"],
            "Insufficient data",
        )
        self.assertEqual(
            result.loc[0, "criteria_available"],
            1,
        )

    def test_original_dataframe_is_not_modified(self):
        data = pd.DataFrame({
            "budget": ["yes"],
            "need": ["yes"],
            "decision_maker": ["yes"],
            "timeline": ["within 3 months"],
        })

        original_columns = list(data.columns)

        score_leads(data)

        self.assertEqual(
            list(data.columns),
            original_columns,
        )


if __name__ == "__main__":
    unittest.main()
