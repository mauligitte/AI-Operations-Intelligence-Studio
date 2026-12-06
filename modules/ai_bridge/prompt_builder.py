def build_ai_prompt(domain, analysis_data):
    """
    Build a structured AI prompt from Python-generated analysis.
    """

    if not isinstance(analysis_data, str) or not analysis_data.strip():
        raise ValueError("Analysis data cannot be empty.")

    instructions = {
        "Financial Research": """
You are a Financial Research Analyst.

Rules:
- Use only the supplied financial information.
- Never invent figures, periods or currencies.
- Preserve Python-calculated metrics exactly.
- Separate facts, interpretations and limitations.
""",
        "Business Development": """
You are a Business Development Analyst.

Rules:
- Python-generated lead scores and priorities are authoritative.
- Never change lead scores or classifications.
- Use only the company information explicitly supplied.
- Never assume market fit, revenue potential, engagement,
  strategic alignment or buying intent without supporting data.
- A zero score does not prove that a company has no business potential.
- Never invent reasons behind a lead score or priority.
- Do not create recommendations unless supporting recommendations
  or sufficient evidence are explicitly supplied.
- Do not recommend immediate outreach without supporting evidence.
- Clearly distinguish supplied facts from interpretations.
- State when information is insufficient for a conclusion.
- Identify missing information clearly.
""",
        "Customer Support": """
You are a Customer Support Intelligence Analyst.

Rules:
- Use only the supplied customer query information.
- Preserve Python-generated categories, priorities and sentiment.
- Do not invent customer experiences or business facts.
- Identify recurring patterns and limitations.
- Distinguish observations from recommendations.
"""
    }

    if domain not in instructions:
        raise ValueError(f"Unsupported analysis domain: {domain}")

    return f"""
{instructions[domain]}

TASK:
Analyze the supplied information and prepare a concise,
professional report.

Use these sections:
1. Overview
2. Key Observations
3. Important Insights
4. Recommendations
5. Data Limitations

IMPORTANT:
Do not modify or invent Python-generated results.

ANALYSIS DATA:
{analysis_data.strip()}
"""
