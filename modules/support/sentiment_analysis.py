def analyze_sentiment(query):
    """Identify customer sentiment using keyword-based rules."""

    if not isinstance(query, str) or not query.strip():
        return "Neutral"

    text = query.lower()

    positive_keywords = [
        "happy", "satisfied", "excellent", "great",
        "good", "thank you", "helpful", "resolved",
        "love", "appreciate"
    ]

    negative_keywords = [
        "angry", "frustrated", "disappointed",
        "poor", "bad", "worst", "unhappy",
        "terrible", "issue", "problem",
        "not working", "failed", "unacceptable"
    ]

    positive_count = sum(
        keyword in text for keyword in positive_keywords
    )

    negative_count = sum(
        keyword in text for keyword in negative_keywords
    )

    if positive_count > negative_count:
        return "Positive"

    elif negative_count > positive_count:
        return "Negative"

    return "Neutral"