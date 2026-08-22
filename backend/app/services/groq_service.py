"""
Pharma Agent - Groq LLM Service Wrapper
Provides structured and robust access to the Groq API (LLaMA3).
"""
import json
import logging
from typing import Optional, Dict, Any, List
from tenacity import retry, stop_after_attempt, wait_exponential
from groq import Groq
from app.config import settings

logger = logging.getLogger(__name__)

_groq_client: Optional[Groq] = None


def get_groq_client() -> Groq:
    """Lazy initialize the Groq client."""
    global _groq_client
    if _groq_client is None:
        _groq_client = Groq(api_key=settings.GROQ_API_KEY)
    return _groq_client


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
def generate_response(
    system_prompt: str,
    user_prompt: str,
    model: str = "llama3-70b-8192",
    temperature: float = 0.1,
    max_tokens: int = 1024,
    expect_json: bool = False
) -> Dict[str, Any]:
    """
    Call Groq API with robust retry and error handling.

    Args:
        system_prompt: System context instructions.
        user_prompt: The user input or data payload.
        model: Groq model name.
        temperature: Default low (0.1) for deterministic structured output.
        max_tokens: Limit output size.
        expect_json: If True, attempts to parse the response as JSON.

    Returns:
        Dict containing:
        {
           "content": str | dict,
           "raw_response": str,
           "usage": {"prompt_tokens": int, "completion_tokens": int, "total_tokens": int},
           "error": str | None
        }
    """
    client = get_groq_client()
    model = model or settings.GROQ_MODEL

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]

    # Use JSON mode if requested (supported on llama3-70b-8192 via groq)
    kwargs = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    if expect_json:
        kwargs["response_format"] = {"type": "json_object"}

    try:
        response = client.chat.completions.create(**kwargs)
        raw_text = response.choices[0].message.content.strip()

        usage = {
            "prompt_tokens": response.usage.prompt_tokens,
            "completion_tokens": response.usage.completion_tokens,
            "total_tokens": response.usage.total_tokens,
        }

        content = raw_text
        if expect_json:
            try:
                content = json.loads(raw_text)
            except json.JSONDecodeError:
                logger.warning("generate_response: Expected JSON, but parsing failed.")
                content = {"error_parsing_json": True, "raw": raw_text}

        return {
            "content": content,
            "raw_response": raw_text,
            "usage": usage,
            "error": None
        }

    except Exception as exc:
        logger.error(f"Groq generation error: {exc}")
        return {
            "content": {} if expect_json else "",
            "raw_response": "",
            "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
            "error": str(exc)
        }
