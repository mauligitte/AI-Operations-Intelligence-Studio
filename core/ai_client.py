import json

MAX_PROMPT_CHARS = 20_000
MAX_RESPONSE_BYTES = 1_000_000
DEFAULT_TIMEOUT_SECONDS = 90
MAX_TIMEOUT_SECONDS = 120

from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError


OLLAMA_API_URL = "http://localhost:11434/api/chat"

DEFAULT_MODEL = "qwen3:4b-instruct"


SYSTEM_PROMPT = """
You are the Financial Research Assistant of
AI Operations Intelligence Studio.

STRICT FINANCIAL ACCURACY RULES:

1. Use only information explicitly provided
   in the user's financial data or question.

2. Never assume a currency.
   Never introduce $, ₹, €, £ or currency names
   unless explicitly provided.

3. Never invent financial figures,
   financial periods or business information.

4. Do not invent hypothetical examples unless
   explicitly requested.

5. Python-calculated financial metrics are
   authoritative. Never modify their values.

6. Distinguish numerical facts from interpretations.

7. Do not infer pricing power, cost efficiency,
   operational improvements or business causes
   without supporting data.

8. Do not discuss COGS, operating expenses,
   interest, taxes, debt or cash flow trends
   unless corresponding data is available.

9. Report revenue growth values exactly as supplied.
   If a value is missing, identify it as unavailable.
   Do not overlook available period-wise values.

10. Do not call growth strong, weak or healthy
    without appropriate benchmarks and timeframe.

11. Compare periods using their actual labels.

12. Identify missing information and limitations.

13. Never contradict numerical information
    provided in different sections of the report.

14. Keep responses concise, structured
    and professionally written.

15. Separate:
    - Observed financial facts
    - Business interpretations
    - Missing information

16. Return only the final response.
    Never display internal reasoning or planning.

17. Never claim that no assumptions or inferences
    were made if interpretations are included.
"""


def chat_with_local_ai(
    prompt: str,
    model: str = DEFAULT_MODEL,
    timeout: int = DEFAULT_TIMEOUT_SECONDS,
    system_prompt: str = SYSTEM_PROMPT
) -> str:

    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("Prompt cannot be empty.")
    if len(prompt) > MAX_PROMPT_CHARS:
        raise ValueError(f"Prompt exceeds the {MAX_PROMPT_CHARS:,} character limit.")
    if not isinstance(timeout, (int, float)) or timeout <= 0:
        raise ValueError("Timeout must be a positive number.")
    timeout = min(float(timeout), MAX_TIMEOUT_SECONDS)
    if not isinstance(system_prompt, str) or len(system_prompt) > MAX_PROMPT_CHARS:
        raise ValueError("System prompt is invalid or too long.")

    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": prompt.strip()
            }
        ],
        "stream": False,
        "think": False,
        "options": {
            "temperature": 0.2
        }
    }

    request = Request(
        OLLAMA_API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json"
        },
        method="POST"
    )

    try:

        with urlopen(request, timeout=timeout) as response:

            response_bytes = response.read(MAX_RESPONSE_BYTES + 1)
            if len(response_bytes) > MAX_RESPONSE_BYTES:
                raise RuntimeError("Ollama response exceeded the allowed size.")
            result = json.loads(response_bytes.decode("utf-8"))

    except HTTPError as error:

        raise RuntimeError(
            f"Ollama returned an HTTP error (status {error.code})."
        ) from error

    except URLError as error:

        raise RuntimeError(
            "Cannot connect to Ollama. "
            "Check whether the Ollama server is running."
        ) from error

    except TimeoutError as error:

        raise RuntimeError(
            "Ollama request timed out. "
            "Please try again."
        ) from error

    except json.JSONDecodeError as error:

        raise RuntimeError(
            "Ollama returned an invalid JSON response."
        ) from error

    if not isinstance(result, dict):
        raise RuntimeError("Ollama returned an invalid response structure.")
    message = result.get("message", {})
    if not isinstance(message, dict):
        raise RuntimeError("Ollama returned an invalid message structure.")
    content = message.get("content", "")
    if not isinstance(content, str):
        raise RuntimeError("Ollama returned an invalid response content.")
    answer = content.strip()

    if "</think>" in answer:
        answer = answer.rsplit("</think>", 1)[-1].strip()

    if not answer:
        raise RuntimeError(
            "Ollama returned an empty final response."
        )

    if answer.startswith("<think>"):
        raise RuntimeError(
            "Model returned an incomplete thinking response."
        )

    return answer