import re


def validate_ai_report(domain, analysis_data, report):
    """
    Detect predefined potentially unsupported claims.

    This is a first-pass rule-based check, not a semantic fact-checker.
    A claim is treated as supported only when its complete sentence
    also appears in the supplied analysis data.
    """

    if not isinstance(analysis_data, str) or not analysis_data.strip():
        raise ValueError("Analysis data cannot be empty.")

    if not isinstance(report, str) or not report.strip():
        raise ValueError("AI report cannot be empty.")

    domains = (
        "Financial Research",
        "Business Development",
        "Customer Support"
    )

    if domain not in domains:
        raise ValueError(f"Unsupported analysis domain: {domain}")

    if domain != "Business Development":
        return []

    checks = [
        (
            r"market fit|market-fit|optimal fit|strong fit",
            "Market-fit claims require supporting source information."
        ),
        (
            r"engagement potential|high engagement",
            "Engagement-potential claims require supporting evidence."
        ),
        (
            r"strategic alignment|strong alignment|maximum alignment|strategic importance|strategic engagement",
            "Strategic-alignment and strategic-importance claims require supporting evidence."
        ),
        (
            r"minimal viability|no business potential|no measurable value",
            "A low score alone does not establish lack of business potential."
        ),
        (
            r"pursue .{0,80} immediately|immediate outreach|prioriti[sz]e .{0,80} immediately",
            "Immediate outreach recommendations need supporting evidence."
        ),
        (
            r"do not engage|should not engage|reject this lead",
            "Lead rejection recommendations need supporting evidence."
        ),
        (
            r"potential for conversion|conversion potential|business value|high likelihood of conversion|strong potential for immediate engagement|potential for partnership|partnership potential",
            "Conversion-potential and business-value claims need supporting evidence."
        ),
        (
            r"assign .{0,80} account executive|dedicated account executive|assign .{0,80} representative|dedicated business development representative",
            "Account-management and representative assignments need supporting evidence."
        ),
        (
            r"discovery call|within 48 hours|schedule .{0,80} call",
            "Specific meeting and timing recommendations need supporting evidence."
        ),
        (
            r"follow[\s-]?up.{0,60}(?:within|in).{0,20}\d+\s*(?:hours?|days?)",
            "Specific follow-up deadlines need supporting evidence."
        ),
    ]

    def normalize(text):
        text = re.sub(r"\s+", " ", text.strip().lower())
        return re.sub(r"[.!?]+$", "", text).strip()

    source_sentences = {
        normalize(sentence)
        for sentence in re.split(r"(?<=[.!?])\s+|\n+", analysis_data)
        if sentence.strip()
    }

    warnings = []

    for pattern, warning in checks:
        matches = list(
            re.finditer(pattern, report, re.IGNORECASE | re.DOTALL)
        )

        for match in matches:
            sentence_start = max(
                report.rfind(".", 0, match.start()),
                report.rfind("!", 0, match.start()),
                report.rfind("?", 0, match.start()),
                report.rfind("\n", 0, match.start())
            ) + 1

            sentence_ends = [
                position for position in (
                    report.find(".", match.end()),
                    report.find("!", match.end()),
                    report.find("?", match.end()),
                    report.find("\n", match.end())
                )
                if position != -1
            ]

            sentence_end = min(sentence_ends) if sentence_ends else len(report)
            report_sentence = normalize(report[sentence_start:sentence_end])

            if report_sentence not in source_sentences:
                warnings.append(warning)
                break

    return warnings
