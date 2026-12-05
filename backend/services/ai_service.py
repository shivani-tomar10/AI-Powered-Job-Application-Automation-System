
import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from dotenv import load_dotenv

load_dotenv()

# Local Ollama configuration
OLLAMA_BASE_URL = os.getenv(
    "OLLAMA_BASE_URL",
    "http://localhost:11434"
).rstrip("/")

OLLAMA_MODEL = os.getenv(
    "OLLAMA_MODEL",
    "qwen2.5:3b"
)

# Hosted Groq configuration
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-20b"
)

GROQ_API_URL = (
    "https://api.groq.com/openai/v1/chat/completions"
)


def generate_with_groq(instructions: str, prompt: str) -> str:
    """Generate an AI response using Groq."""

    if not GROQ_API_KEY:
        raise RuntimeError(
            "GROQ_API_KEY is missing from the environment."
        )

    payload = {
        "model": GROQ_MODEL,
        "messages": [
            {
                "role": "system",
                "content": instructions
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "temperature": 0.3,
        "response_format": {
            "type": "json_object"
        }
    }

    request = Request(
        GROQ_API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "User-Agent": "JobPilotAI/1.0"
        },
        method="POST"
    )

    try:
        with urlopen(request, timeout=120) as response:
            result = json.loads(
                response.read().decode("utf-8")
            )

        choices = result.get("choices", [])

        if not choices:
            raise RuntimeError(
                "Groq returned no response. Please try again."
            )

        generated_text = (
            choices[0]
            .get("message", {})
            .get("content", "")
            .strip()
        )

        if not generated_text:
            raise RuntimeError(
                "Groq returned an empty response."
            )

        return generated_text

    except HTTPError as error:
        details = error.read().decode(
            "utf-8",
            errors="replace"
        )

        raise RuntimeError(
            f"Groq API error ({error.code}): {details}"
        ) from error

    except URLError as error:
        raise RuntimeError(
            f"Could not connect to Groq API: {error.reason}"
        ) from error


def generate_with_ollama(instructions: str, prompt: str) -> str:
    """Generate an AI response using local Ollama."""

    payload = {
        "model": OLLAMA_MODEL,
        "system": instructions,
        "prompt": prompt,
        "stream": False,
        "format": "json"
    }

    request = Request(
        f"{OLLAMA_BASE_URL}/api/generate",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "User-Agent": "JobPilotAI/1.0"
        },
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
            "Please make sure Ollama is installed and running."
        ) from error


def generate_ai_response(instructions: str, prompt: str) -> str:
    """Use Groq when configured; otherwise use local Ollama."""

    if GROQ_API_KEY:
        return generate_with_groq(instructions, prompt)

    return generate_with_ollama(instructions, prompt)
