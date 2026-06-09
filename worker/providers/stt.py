"""Remote Deepgram STT client (CPU-only, no local Whisper)."""

from __future__ import annotations

from agent.pipeline.stt_config import get_stt_provider, is_deepgram_provider
from agent.pipeline.stt_factory import build_stt, resolve_stt_log_fields
from agent.pipeline.stt_warmup import warmup_stt


def build_stt_client(language: str, *, http_session=None):
    return build_stt(language, http_session=http_session)


async def warmup(language: str, *, http_session=None) -> dict:
    return await warmup_stt(language, http_session=http_session)


def provider_name() -> str:
    return get_stt_provider()


def is_remote_deepgram() -> bool:
    return is_deepgram_provider()
