from modules.support.sentiment_analysis import analyze_sentiment


def test_positive_sentiment():
    assert analyze_sentiment(
        "I am very happy with your excellent service."
    ) == "Positive"


def test_negative_sentiment():
    assert analyze_sentiment(
        "I am frustrated and disappointed with this service."
    ) == "Negative"


def test_neutral_sentiment():
    assert analyze_sentiment(
        "I want to know more about this product."
    ) == "Neutral"


def test_empty_query():
    assert analyze_sentiment("") == "Neutral"


def test_positive_and_negative_keywords():
    assert analyze_sentiment(
        "The service is good but the support is terrible."
    ) == "Neutral"