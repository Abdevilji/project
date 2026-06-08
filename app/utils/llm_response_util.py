import json
import os
import requests
from typing import Any, Dict
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")


def get_gemini_config():
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise EnvironmentError("GEMINI_API_KEY environment variable is not set")

    return {
        "provider": "gemini",
        "model": "gemini-2.5-flash-lite",
        "api_key": api_key,
        "api_base": "https://generativelanguage.googleapis.com/v1beta/openai",
        "timeout": 30,
    }

def llmtoolcall(prompt: str, max_tokens: int = 512, temperature: float = 0.5) -> str:
    """Generate a response from Gemini based on the prompt."""
    config = get_gemini_config()
    headers = {
        "Authorization": f"Bearer {config['api_key']}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": config["model"],
        "messages": [{"role": "user", "content": prompt}],
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    response = requests.post(
        f"{config['api_base']}/chat/completions",
        json=payload,
        headers=headers,
        timeout=config["timeout"],
    )
    # response.raise_for_status()
    if response.status_code != 200:
        print("Status:", response.status_code)
        print("Response:", response.text)
        response.raise_for_status()
    data = response.json()
    logging_info = {
        "prompt": prompt,
        "response": data,
    }
    print("LLM Tool Call Log:", logging_info)
    return data["choices"][0]["message"]["content"].strip()


def parse_llm_json_response(response_text: str) -> dict:
    try:
        start = response_text.index("{")
        end = response_text.rindex("}") + 1
        payload = response_text[start:end]
        print("Extracted JSON Payload:", payload)
        return json.loads(payload)
    except (ValueError, json.JSONDecodeError):
        try:
            return json.loads(response_text)
        except json.JSONDecodeError:
            return {}
