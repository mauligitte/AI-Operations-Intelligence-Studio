import unittest

from modules.business.lead_recommendations import (
    generate_lead_recommendations,
)


class TestLeadRecommendations(unittest.TestCase):

    def test_missing_bant_information(self):
        lead = {
            "budget": None,
            "need": None,
            "decision_maker": None,
            "timeline": None,
        }

        result = generate_lead_recommendations(lead)

        self.assertEqual(len(result), 4)
        self.assertTrue(
            any("budget" in item.lower() for item in result)
        )
        self.assertTrue(
            any("business need" in item.lower() for item in result)
        )
        self.assertTrue(
            any("decision-maker" in item.lower() for item in result)
        )
        self.assertTrue(
            any("timeline" in item.lower() for item in result)
        )

    def test_negative_bant_information(self):
        lead = {
            "budget": "no",
            "need": "no",
            "decision_maker": "no",
            "timeline": "within 3 months",
        }

        result = generate_lead_recommendations(lead)

        self.assertTrue(
            any("budget availability" in item.lower() for item in result)
        )
        self.assertTrue(
            any("business need" in item.lower() for item in result)
        )
        self.assertTrue(
            any("decision-making authority" in item.lower() for item in result)
        )

    def test_long_term_timeline(self):
        lead = {
            "budget": "yes",
            "need": "yes",
            "decision_maker": "yes",
            "timeline": "more than 6 months",
        }

        result = generate_lead_recommendations(lead)

        self.assertTrue(
            any("long-term follow-up" in item.lower() for item in result)
        )

    def test_complete_bant_information(self):
        lead = {
            "budget": "yes",
            "need": "yes",
            "decision_maker": "yes",
            "timeline": "within 3 months",
        }

        result = generate_lead_recommendations(lead)

        self.assertFalse(
            any("collect the missing" in item.lower() for item in result)
        )
        self.assertFalse(
            any("identify the relevant decision-maker" in item.lower() for item in result)
        )


if __name__ == "__main__":
    unittest.main()