import pytest

from modules.ai_bridge.report_validator import validate_ai_report


SOURCE = """
Total Leads: 1
High Priority: 1
ABC Technologies: Score 100, High Priority
"""


def test_detects_strategic_alignment_claim():
    warnings = validate_ai_report(
        "Business Development",
        SOURCE,
        "The lead demonstrates strong alignment with business criteria."
    )
    assert any("alignment" in warning.lower() for warning in warnings)


def test_detects_conversion_and_partnership_claim():
    warnings = validate_ai_report(
        "Business Development",
        SOURCE,
        "The company has high potential for conversion and partnership."
    )
    assert any("potential" in warning.lower() for warning in warnings)


def test_detects_immediate_outreach_claim():
    warnings = validate_ai_report(
        "Business Development",
        SOURCE,
        "Prioritize ABC Technologies for immediate outreach."
    )
    assert any("outreach" in warning.lower() for warning in warnings)


def test_detects_dedicated_representative_claim():
    warnings = validate_ai_report(
        "Business Development",
        SOURCE,
        "Assign a dedicated business development representative."
    )
    assert any("representative" in warning.lower() for warning in warnings)


def test_detects_time_bound_follow_up_claim():
    warnings = validate_ai_report(
        "Business Development",
        SOURCE,
        "Follow up with the company within the next 48 hours."
    )
    assert any("follow-up" in warning.lower() for warning in warnings)


def test_supported_claim_is_not_flagged():
    supported_source = SOURCE + "\nStrong alignment with business criteria."
    warnings = validate_ai_report(
        "Business Development",
        supported_source,
        "Strong alignment with business criteria."
    )
    assert warnings == []


def test_other_domains_return_no_predefined_warnings():
    assert validate_ai_report(
        "Financial Research",
        "Revenue: 100",
        "Revenue increased."
    ) == []


def test_empty_analysis_data_is_rejected():
    with pytest.raises(ValueError):
        validate_ai_report("Business Development", "", "A report")


def test_empty_report_is_rejected():
    with pytest.raises(ValueError):
        validate_ai_report("Business Development", SOURCE, "")


def test_invalid_domain_is_rejected():
    with pytest.raises(ValueError):
        validate_ai_report("Invalid Domain", SOURCE, "A report")



def test_unrelated_source_phrase_does_not_suppress_claim_warning():
    source = SOURCE + "\nThe company asked about engagement potential."
    warnings = validate_ai_report(
        "Business Development",
        source,
        "ABC Technologies has high engagement potential."
    )
    assert any("Engagement-potential" in warning for warning in warnings)


def test_conversion_account_assignment_and_meeting_claims_are_detected():
    report = (
        "The lead has strong potential for conversion. "
        "Assign a dedicated account executive. "
        "Schedule a discovery call within 48 hours."
    )
    warnings = validate_ai_report(
        "Business Development",
        SOURCE,
        report
    )
    assert any("Conversion-potential" in warning for warning in warnings)
    assert any("Account-management" in warning for warning in warnings)
    assert any("meeting and timing" in warning for warning in warnings)
