import pandas as pd


BANT_FIELDS = [
    "budget",
    "need",
    "decision_maker",
    "timeline",
]

POINTS_PER_CRITERION = 25


def _normalize_text(value):
    """Convert a value into normalized text."""
    if pd.isna(value):
        return ""

    return str(value).strip().lower()


def _score_yes_no(value):
    """
    Score confirmed BANT criteria.

    Yes/confirmed = 25 points
    No/not confirmed = 0 points
    Unknown/empty = unavailable
    """
    text = _normalize_text(value)

    if text in {
        "yes",
        "y",
        "true",
        "confirmed",
        "available",
        "identified",
    }:
        return POINTS_PER_CRITERION, True

    if text in {
        "no",
        "n",
        "false",
        "not confirmed",
        "unavailable",
        "not identified",
    }:
        return 0, True

    return 0, False


def _score_timeline(value):
    """
    Score purchase timeline.

    Immediate / within 3 months = 25
    Within 6 months = 15
    More than 6 months = 5
    Unknown = unavailable
    """
    text = _normalize_text(value)

    if not text:
        return 0, False

    if text in {
        "immediate",
        "now",
        "this month",
        "within 1 month",
        "within 3 months",
        "0-3 months",
        "1-3 months",
        "this quarter",
    }:
        return 25, True

    if text in {
        "within 6 months",
        "3-6 months",
        "this half-year",
    }:
        return 15, True

    if text in {
        "more than 6 months",
        "6+ months",
        "over 6 months",
        "later",
        "long term",
    }:
        return 5, True

    return 0, False


def score_lead(row):
    """
    Calculate a transparent BANT lead score.

    Returns:
        score: normalized score from 0 to 100
        priority: High, Medium, Low, or Insufficient data
        confidence: data completeness description
        criteria_available: number of usable BANT criteria
        criteria_missing: number of unavailable BANT criteria
    """
    earned_points = 0
    missing_fields = []
    available_criteria = 0

    for field in BANT_FIELDS:
        value = row.get(field, None)

        if field == "timeline":
            points, available = _score_timeline(value)
        else:
            points, available = _score_yes_no(value)

        if available:
            earned_points += points
            available_criteria += 1
        else:
            missing_fields.append(field)

    missing_criteria = len(BANT_FIELDS) - available_criteria

    if available_criteria == 0:
        normalized_score = None
    else:
        maximum_available_points = (
            available_criteria * POINTS_PER_CRITERION
        )

        normalized_score = round(
            earned_points / maximum_available_points * 100,
            2,
        )

    if available_criteria < 2:
        priority = "Insufficient data"
        confidence = "Low"
    else:
        confidence = (
            "High"
            if available_criteria == 4
            else "Moderate"
        )

        if normalized_score >= 75:
            priority = "High"
        elif normalized_score >= 50:
            priority = "Medium"
        else:
            priority = "Low"

    return {
        "lead_score": normalized_score,
        "lead_priority": priority,
        "data_confidence": confidence,
        "criteria_available": available_criteria,
        "criteria_missing": missing_criteria,
                "missing_bant_fields": missing_fields,
    }


def score_leads(data):
    """
    Score a DataFrame of business leads.

    Expected columns:
        budget
        need
        decision_maker
        timeline

    Missing columns are treated as unavailable information.
    The original DataFrame is not modified.
    """
    if not isinstance(data, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    if data.empty:
        raise ValueError("Lead dataset is empty.")

    result = data.copy()

    scores = result.apply(
        score_lead,
        axis=1,
        result_type="expand",
    )

    for column in scores.columns:
        result[column] = scores[column]

    return result
