import pytest

from core.ai_client import chat_with_local_ai


def test_rejects_empty_prompt():
    with pytest.raises(ValueError, match="empty"):
        chat_with_local_ai("   ")


def test_rejects_oversized_prompt():
    with pytest.raises(ValueError, match="character limit"):
        chat_with_local_ai("x" * 20_001)


def test_rejects_nonpositive_timeout():
    with pytest.raises(ValueError, match="positive"):
        chat_with_local_ai("hello", timeout=0)
