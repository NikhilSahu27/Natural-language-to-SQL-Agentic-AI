import requests
from src.config import (
    TIGER_AI_GATEWAY_URL,
    TIGER_AI_GATEWAY_API_KEY,
    TIGER_AI_GATEWAY_MODEL,
)
import os
import json


def call_llm(messages: list, stream: bool = False, on_token=None) -> str:
    """
    Sends messages to the Tiger AI Gateway.
    If stream=True, yields/prints tokens live as they arrive.
    """
    if not TIGER_AI_GATEWAY_API_KEY:
        raise ValueError("TIGER_AI_GATEWAY_API_KEY is missing. Check your .env file.")

    headers = {
        "Authorization": f"Bearer {TIGER_AI_GATEWAY_API_KEY}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": TIGER_AI_GATEWAY_MODEL,
        "messages": messages,
        "temperature": 0.0,
        "stream": stream,
    }

    response = requests.post(
        TIGER_AI_GATEWAY_URL, headers=headers, json=payload, stream=stream, timeout=60
    )
    response.raise_for_status()

    if not stream:
        return response.json()["choices"][0]["message"]["content"]

    # Handle Streaming Response (Server-Sent Events)
    full_content = ""
    for line in response.iter_lines():
        if line:
            line_str = line.decode("utf-8")
            if line_str.startswith("data: "):
                data_str = line_str[6:].strip()
                if data_str == "[DONE]":
                    break
                try:
                    data_json = json.loads(data_str)
                    delta = data_json["choices"][0]["delta"].get("content", "")
                    if delta:
                        full_content += delta
                        if on_token:
                            on_token(delta)
                        else:
                            # Stream live to terminal!
                            print(delta, end="", flush=True)
                except Exception:
                    continue
    return full_content
