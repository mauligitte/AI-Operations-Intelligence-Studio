from modules.support.query_classifier import classify_query


def test_billing_query():
    result = classify_query("My payment failed and I need help.")
    assert result["category"] == "Billing & Payment"
    assert result["priority"] == "Medium"


def test_account_access_query():
    result = classify_query("I cannot login to my account.")
    assert result["category"] == "Account Access"
    assert result["priority"] == "High"


def test_technical_issue_query():
    result = classify_query("The application keeps crashing.")
    assert result["category"] == "Technical Issue"


def test_product_information_query():
    result = classify_query("Please share product pricing details.")
    assert result["category"] == "Product Information"


def test_general_inquiry():
    result = classify_query("I have a general question.")
    assert result["category"] == "General Inquiry"


def test_empty_query():
    result = classify_query("")
    assert result["category"] == "Unclassified"
    assert result["priority"] == "Unknown"
def test_frustrated_customer_gets_medium_priority():
    result = classify_query(
        "I am frustrated and disappointed with the support."
    )
    assert result["priority"] == "Medium"