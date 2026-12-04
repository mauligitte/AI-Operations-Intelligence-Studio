from modules.business.lead_scoring import score_leads
from modules.business.lead_recommendations import (
    generate_lead_recommendations,
)
from core.ai_client import chat_with_local_ai


BUSINESS_SYSTEM_PROMPT = """
You are a Business Development Intelligence Analyst.

Analyze the Python-generated business development summary.

STRICT RULES:
1. Python-calculated scores and priorities are authoritative.
2. Never recalculate or change lead scores.
3. Never invent company facts or business requirements.
4. Never duplicate or omit named leads.
5. Use the exact missing BANT fields provided by Python.
6. Use only Python-generated recommendations.
7. Never create additional recommendations.
8. Never recommend collecting information already available.
9. Never assume a lead is ready for a proposal or purchase.
10. Never assume previous engagement history.
11. Distinguish observations from recommendations.
12. Do not expose internal reasoning.
13. Treat "Insufficient data" as a separate lead classification,
    not as a fully qualified priority category.
14. Do not describe missing BANT information as complete.
15. Avoid absolute claims such as "not subject to manual override."
16. Explain that lead scores are based only on the supplied dataset.
17. Do not create new actions, tasks, or recommendations.
18. Do not expand Python-generated recommendations into additional actions.
19. Reproduce Python-generated recommendations exactly as supplied.
20. Do not suggest calls, meetings, outreach, or assessments unless
    explicitly included in Python-generated recommendations.
21. Do not add a final disclaimer about manual overrides.
Use these sections:
- Lead Overview
- Key Observations
- Priority Leads
- Recommended Next Actions
- Data Limitations
REPORT QUALITY:
- Clearly distinguish High, Medium, Low, and Insufficient data classifications.
- Never describe an Insufficient data lead as High priority.
- Mention exact missing BANT fields for incomplete leads.
- Keep recommendations consistent with Python-generated recommendations.
- Avoid repetitive statements and unnecessary disclaimers.
- Use professional business analyst language.
Keep the report concise, factual, and professional.
"""


def analyze_business_leads(data):
    """
    Score business leads and generate evidence-based AI analysis.
    """

    if data is None or data.empty:
        raise ValueError("Lead dataset is empty.")

    scored_data = score_leads(data)

    priority_counts = (
        scored_data["lead_priority"]
        .value_counts()
        .to_dict()
    )

    lead_records = []

    for index, row in scored_data.iterrows():

        company = row.get(
            "company",
            row.get("company_name", f"Lead {index + 1}")
        )

        if company is None or str(company).strip() == "":
            company = f"Lead {index + 1}"

        # Python generates deterministic recommendations.
        recommendations = generate_lead_recommendations(
            row.to_dict()
        )

        lead_records.append({
            "company": str(company),
            "lead_score": row["lead_score"],
            "lead_priority": row["lead_priority"],
            "data_confidence": row["data_confidence"],
            "missing_bant_fields": row["missing_bant_fields"],
            "criteria_available": row["criteria_available"],
            "criteria_missing": row["criteria_missing"],
            "recommendations": recommendations,
        })

    python_summary = {
        "total_leads": len(scored_data),
        "priority_breakdown": {
            "High": priority_counts.get("High", 0),
            "Medium": priority_counts.get("Medium", 0),
            "Low": priority_counts.get("Low", 0),
            "Insufficient data": priority_counts.get(
                "Insufficient data", 0
            ),
        },
        "lead_records": lead_records,
    }

    prompt = f"""
Prepare a professional business development report.

Use the following Python-generated information.

IMPORTANT:
- All counts, scores and priorities are authoritative.
- Use the exact recommendations supplied for each lead.
- Do not invent, modify or add recommendations.
- Do not classify Insufficient Data leads as High priority.
- Do not claim proposal readiness.
- Include each company exactly once.

PYTHON-GENERATED SUMMARY:

{python_summary}

Prepare the report using the required sections.
"""

    ai_analysis = chat_with_local_ai(
        prompt=prompt,
        system_prompt=BUSINESS_SYSTEM_PROMPT,
    )

    return {
        "scored_data": scored_data,
        "python_summary": python_summary,
        "ai_analysis": ai_analysis,
    }