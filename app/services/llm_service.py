"""Calls to the VietMind model through its OpenAI-compatible endpoint."""
from collections.abc import Sequence

from langchain_core.messages import AIMessage, BaseMessage
from openai import OpenAI

from app.config.config import get_settings

MODEL = "hoangchihien3011/VietMind"

openai_client = OpenAI(base_url=get_settings().gpt_oss_url, api_key="EMPTY")


def classify(prompt: str) -> str:
    """Return the model's normalized label for a classification prompt."""
    response = openai_client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        extra_body={"reasoning_effort": "medium"},
        max_tokens=16000,
    )
    return response.choices[0].message.content.strip().lower()


def generate_reply(system_prompt: str, user_message: str, history: Sequence[BaseMessage]) -> str:
    """Generate a reply, using only the last 3 history messages to limit tokens."""
    messages = [{"role": "system", "content": system_prompt}]
    for msg in history[-3:]:
        role = "assistant" if isinstance(msg, AIMessage) else "user"
        messages.append({"role": role, "content": msg.content[:500]})
    messages.append({"role": "user", "content": user_message})

    response = openai_client.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=0.3,
        max_tokens=8000,  # Safe limit for output
    )
    return response.choices[0].message.content
