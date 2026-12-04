def _normalize(value):
    """Normalize input values for consistent rule checking."""
    if value is None:
        return ""

    text = str(value).strip().lower()

    if text in {"", "nan", "none"}:
        return ""

    return text


def generate_lead_recommendations(lead):
    """
    Generate deterministic, evidence-based recommendations
    using the actual BANT information available for a lead.

    This function does not change lead scores or priorities.
    """

    recommendations = []

    budget = _normalize(lead.get("budget"))
    need = _normalize(lead.get("need"))
    decision_maker = _normalize(lead.get("decision_maker"))
    timeline = _normalize(lead.get("timeline"))

    # Budget recommendations
    if not budget:
        recommendations.append(
            "Collect the missing budget information."
        )
    elif budget in {"no", "n", "false", "unavailable"}:
        recommendations.append(
            "Clarify budget availability and any budget constraints."
        )

    # Business need recommendations
    if not need:
        recommendations.append(
            "Identify and document the business need."
        )
    elif need in {"no", "n", "false", "not confirmed"}:
        recommendations.append(
            "Reassess whether the offering addresses a confirmed business need."
        )

    # Decision-maker recommendations
    if not decision_maker:
        recommendations.append(
            "Identify the relevant decision-maker."
        )
    elif decision_maker in {
        "no", "n", "false", "not identified"
    }:
        recommendations.append(
            "Clarify who has decision-making authority."
        )

    # Timeline recommendations
    if not timeline:
        recommendations.append(
            "Confirm the expected purchase timeline."
        )
    elif timeline in {
        "more than 6 months",
        "6+ months",
        "over 6 months",
        "later",
        "long term",
    }:
        recommendations.append(
            "Consider a long-term follow-up based on the stated timeline."
        )
    else:
        recommendations.append(
            "Use the stated timeline to plan follow-up and verify that it remains current."
        )

    if not recommendations:
        recommendations.append(
            "Review the complete BANT information and confirm engagement history before deciding the next action."
        )

    return recommendations