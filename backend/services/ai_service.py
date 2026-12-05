
import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from dotenv import load_dotenv

load_dotenv()

# Ollama configuration for local development
OLLAMA_BASE_URL = os.getenv(
    "OLLAMA_BASE_URL",
    "http://localhost:11434"
)

OLLAMA_MODEL = os.getenv(
    "OLLAMA_MODEL",
    "qwen2.5:3b"
)

# Gemini configuration for cloud deployment
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash"
)

GEMINI_API_URL = (
    f"https://generativelanguage.googleapis.com/v1beta/"
    f"models/{GEMINI_MODEL}:generateContent"
)


def generate_with_gemini(
    instructions: str,
    prompt: str
) -> str:
    """Generate an AI response using the Gemini API."""

    payload = {
        "system_instruction": {
            "parts": [
                {"text": instructions}
            ]
        },
        "contents": [
            {
                "parts": [
                    {"text": prompt}
                ]
            }
        ],
        "generationConfig": {
            "temperature": 0.4
        }
    }

    request = Request(
        GEMINI_API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": GEMINI_API_KEY
        },
        method="POST"
    )

    try:
        with urlopen(request, timeout=180) as response:
            result = json.loads(
                response.read().decode("utf-8")
            )

        candidates = result.get("candidates", [])

        if not candidates:
            raise RuntimeError(
                "Gemini returned no response. "
                "Please try again."
            )

        parts = (
            candidates[0]
            .get("content", {})
            .get("parts", [])
        )

        generated_text = "".join(
            part.get("text", "")
            for part in parts
        ).strip()

        if not generated_text:
            raise RuntimeError(
                "Gemini returned an empty response."
            )

        return generated_text

    except HTTPError as error:
        details = error.read().decode(
            "utf-8",
            errors="replace"
        )

        raise RuntimeError(
            f"Gemini API error ({error.code}): {details}"
        ) from error

    except URLError as error:
        raise RuntimeError(
            f"Could not connect to Gemini API: {error.reason}"
        ) from error


def generate_with_ollama(
    instructions: str,
    prompt: str
) -> str:
    """Generate an AI response using local Ollama."""

    url = f"{OLLAMA_BASE_URL}/api/generate"

    payload = {
        "model": OLLAMA_MODEL,
        "system": instructions,
        "prompt": prompt,
        "stream": False
    }

    request = Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urlopen(request, timeout=180) as response:
            result = json.loads(
                response.read().decode("utf-8")
            )

        generated_text = result.get("response", "").strip()

        if not generated_text:
            raise RuntimeError(
                "Ollama returned an empty response."
            )

        return generated_text

    except HTTPError as error:
        details = error.read().decode(
            "utf-8",
            errors="replace"
        )

        raise RuntimeError(
            f"Ollama API error ({error.code}): {details}"
        ) from error

    except URLError as error:
        raise RuntimeError(
            "Cannot connect to Ollama. "
            "Make sure Ollama is running."
        ) from error


def generate_ai_response(
    instructions: str,
    prompt: str
) -> str:
    """
    Use Gemini when its API key is configured.
    Otherwise, use local Ollama.
    """

    if GEMINI_API_KEY:
        return generate_with_gemini(
            instructions,
            prompt
        )

    return generate_with_ollama(
        instructions,
        prompt
    )
