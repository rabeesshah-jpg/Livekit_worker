"""Remote OpenRouter LLM client."""

from __future__ import annotations

from agent.pipeline.llm_openrouter import build_openrouter_llm
from worker.settings import resolve_openrouter_model


def build_llm_client():
    return build_openrouter_llm()


def model_name() -> str:
    return resolve_openrouter_model()
