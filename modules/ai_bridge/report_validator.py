import re


def validate_ai_report(domain, analysis_data, report):
    """
    Flag predefined unsupported claims in an AI-generated report.

    This is a basic rule-based warning system, not a guarantee
    that every statement is factually correct.
    """

    if not isinstance(analysis_data, str) or not analysis_data.strip():
        raise ValueError("Analysis data cannot be empty.")

    if not isinstance(report, str) or not report.strip():
        raise ValueError("AI report cannot be empty.")

    if domain not in (
        "Financial Research",
        "Business Development",
        "Customer Support"
    ):
        raise ValueError(f"Unsupported analysis domain: {domain}")

    warnings = []

    if domain == "Business Development":

        checks = [
            (
                r"market fit|market-fit",
                "Market-fit claims require supporting source information."
            ),
            (
                r"engagement potential|high engagement",
                "Engagement-potential claims require supporting evidence."
            ),
            (
                r"strategic alignment|strong alignment",
                "Strategic-alignment claims require supporting evidence."
            ),
            (
                r"minimal viability|no business potential|no measurable value",
                "A low score alone does not establish lack of business potential."
            ),
            (
                r"pursue .* immediately|immediate outreach|prioriti[sz]e .* immediately",
                "Immediate outreach recommendations need supporting evidence."
            ),
            (
                r"do not engage|should not engage|reject this lead",
                "Lead rejection recommendations need supporting evidence."
            ),
            (
                r"potential for conversion|conversion potential|business value|high likelihood of conversion|strong potential for immediate engagement",
                "Conversion-potential and business-value claims need supporting evidence."
            ),
            (
                r"maximum alignment|strategic importance",
                "Alignment and strategic-importance claims need supporting evidence."
            ),
            (
                r"assign .* account executive|dedicated account executive",
                "Account-management assignments need supporting evidence."
            ),
            (
                r"discovery call|within 48 hours|schedule .* call",
                "Specific meeting and timing recommendations need supporting evidence."
            )
        ]

        source = analysis_data.lower()
        generated_report = report.lower()

        for pattern, warning in checks:
            if re.search(pattern, generated_report, re.IGNORECASE):
                if not re.search(pattern, source, re.IGNORECASE):
                    warnings.append(warning)

    return warnings
