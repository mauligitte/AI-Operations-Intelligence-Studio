def classify_query(query):
    """Classify customer queries using keyword-based rules."""

    if not isinstance(query, str) or not query.strip():
        return {
            "category": "Unclassified",
            "priority": "Unknown"
        }

    text = query.lower()

    categories = {
        "Billing & Payment": [
            "payment", "bill", "billing", "refund",
            "invoice", "charge", "transaction"
        ],
        "Account Access": [
            "login", "log in", "password", "account",
            "sign in", "locked", "access"
        ],
        "Technical Issue": [
            "error", "bug", "crash", "not working",
            "technical", "failed", "issue",
            "service down", "completely down",
            "system down", "outage"
        ],
        "Product Information": [
            "product", "feature", "price", "pricing",
            "details", "information"
        ]
    }

    category = "General Inquiry"

    for label, keywords in categories.items():
        if any(keyword in text for keyword in keywords):
            category = label
            break

    high_priority_keywords = [
        "urgent", "critical", "immediately",
        "unable to access", "completely down",
        "service down", "system down", "outage",
        "cannot login", "can't login",
        "cannot log in", "can't log in"
    ]

    medium_priority_keywords = [
        "not working", "error", "failed",
        "refund", "payment issue",
        "frustrated", "disappointed", "angry",
        "unhappy", "terrible", "unacceptable",
        "poor service", "bad experience"
    ]

    if any(word in text for word in high_priority_keywords):
        priority = "High"
    elif any(word in text for word in medium_priority_keywords):
        priority = "Medium"
    else:
        priority = "Low"

    return {
        "category": category,
        "priority": priority
    }
