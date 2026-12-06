import pytest

from modules.ai_bridge.prompt_builder import build_ai_prompt


def test_financial_prompt_generation():
    prompt = build_ai_prompt("Financial Research", "Revenue increased.")
    assert "Financial Research Analyst" in prompt
    assert "Revenue increased." in prompt


def test_business_prompt_generation():
    prompt = build_ai_prompt("Business Development", "Lead score: 75")
    assert "Business Development Analyst" in prompt
    assert "Lead score: 75" in prompt


def test_support_prompt_generation():
    prompt = build_ai_prompt("Customer Support", "Negative sentiment: 2")
    assert "Customer Support Intelligence Analyst" in prompt
    assert "Negative sentiment: 2" in prompt


def test_empty_analysis_rejected():
    with pytest.raises(ValueError):
        build_ai_prompt("Financial Research", "")


def test_invalid_domain_rejected():
    with pytest.raises(ValueError):
        build_ai_prompt("Unknown Module", "Sample data")


def test_python_results_protected():
    prompt = build_ai_prompt("Business Development", "Lead score: 85")
    assert "Never change lead scores" in prompt


def test_business_prompt_prevents_unsupported_assumptions():
    prompt = build_ai_prompt(
        "Business Development",
        "Future Enterprises: Score 0, Low Priority"
    )

    assert "A zero score does not prove" in prompt
    assert "Never invent reasons behind a lead score" in prompt
    assert "without supporting evidence" in prompt


def test_validator_detects_unsupported_market_fit():
    from modules.ai_bridge.report_validator import validate_ai_report

    warnings = validate_ai_report(
        "Business Development",
        "Future Enterprises: Score 0, Low Priority",
        "Future Enterprises demonstrates strong market fit."
    )

    assert any("Market-fit claims" in warning for warning in warnings)


def test_validator_detects_unsupported_immediate_outreach():
    from modules.ai_bridge.report_validator import validate_ai_report

    warnings = validate_ai_report(
        "Business Development",
        "ABC Technologies: Score 100, High Priority",
        "Pursue ABC Technologies immediately."
    )

    assert any("Immediate outreach" in warning for warning in warnings)


def test_validator_accepts_supported_claim():
    from modules.ai_bridge.report_validator import validate_ai_report

    warnings = validate_ai_report(
        "Business Development",
        "ABC Technologies has strong market fit.",
        "ABC Technologies has strong market fit."
    )

    assert warnings == []


def test_validator_rejects_empty_report():
    from modules.ai_bridge.report_validator import validate_ai_report

    with pytest.raises(ValueError):
        validate_ai_report(
            "Business Development",
            "Sample analysis",
            ""
        )


def test_validator_detects_unsupported_conversion_potential():
    from modules.ai_bridge.report_validator import validate_ai_report

    warnings = validate_ai_report(
        "Business Development",
        "ABC Technologies: Score 100, High Priority",
        "ABC Technologies has strong potential for conversion."
    )

    assert any("Conversion-potential" in warning for warning in warnings)


def test_validator_detects_unsupported_strategic_importance():
    from modules.ai_bridge.report_validator import validate_ai_report

    warnings = validate_ai_report(
        "Business Development",
        "ABC Technologies: Score 100, High Priority",
        "ABC Technologies has strategic importance."
    )

    assert any("strategic-importance" in warning for warning in warnings)


def test_validator_detects_unsupported_account_assignment():
    from modules.ai_bridge.report_validator import validate_ai_report

    warnings = validate_ai_report(
        "Business Development",
        "ABC Technologies: Score 100, High Priority",
        "Assign a dedicated account executive."
    )

    assert any("Account-management" in warning for warning in warnings)


def test_validator_detects_unsupported_meeting_timing():
    from modules.ai_bridge.report_validator import validate_ai_report

    warnings = validate_ai_report(
        "Business Development",
        "ABC Technologies: Score 100, High Priority",
        "Schedule a discovery call within 48 hours."
    )

    assert any("meeting and timing" in warning for warning in warnings)
