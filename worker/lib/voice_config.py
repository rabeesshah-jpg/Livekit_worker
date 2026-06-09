"""TTS voice resolution from LiveKit job metadata (no Django)."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Any

from agent.pipeline.voice_presets import resolve_tts_config


def _env(name: str, default: str = "") -> str:
    return (os.environ.get(name) or default).strip()


def effective_tts_voice(cfg: dict) -> str:
    provider = (cfg.get("provider_voice_id") or "").strip()
    if provider:
        return provider
    return str(
        cfg.get("fallback_voice")
        or cfg.get("voice")
        or cfg.get("predefined_voice_id")
        or _env("TTS_VOICE", "M1")
        or "M1"
    )


def resolve_fallback_voice(persona_id: str = "", *, language: str = "en") -> str:
    cfg = resolve_tts_config(persona_id, language=language)
    return str(
        cfg.get("voice")
        or cfg.get("predefined_voice_id")
        or _env("TTS_VOICE", "M1")
        or "M1"
    )


@dataclass
class SessionSnapshot:
    """Minimal call session fields loaded from Postgres or job metadata."""

    id: str = ""
    room_name: str = ""
    persona_id: str = ""
    language: str = "en"
    system_prompt: str = ""
    voice_mode: str = "preset"
    provider_voice_id: str = ""
    fallback_voice: str = ""
    voice_profile_id: str | None = None
    voice_profile_provider_voice_id: str = ""


def merge_tts_config_from_sources(
    *,
    language: str,
    persona_id: str = "",
    meta: dict | None = None,
    db_session: SessionSnapshot | None = None,
) -> dict[str, str]:
    meta = meta or {}
    fb = resolve_fallback_voice(persona_id, language=language)
    voice_mode = "preset"
    provider_voice_id = ""
    voice_profile_id = ""

    if db_session:
        fb = (db_session.fallback_voice or "").strip() or fb
        persona_id = db_session.persona_id or persona_id
        if (db_session.provider_voice_id or "").strip():
            provider_voice_id = db_session.provider_voice_id.strip()
            voice_mode = "custom"
        if db_session.voice_profile_id:
            voice_profile_id = str(db_session.voice_profile_id)
            vp_id = (db_session.voice_profile_provider_voice_id or "").strip()
            if vp_id:
                provider_voice_id = vp_id
                voice_mode = "custom"

    if meta.get("voice_mode") in ("preset", "custom"):
        voice_mode = str(meta["voice_mode"])
    if (meta.get("provider_voice_id") or meta.get("voice_id") or "").strip():
        provider_voice_id = str(meta.get("provider_voice_id") or meta.get("voice_id")).strip()
        voice_mode = "custom"
    if meta.get("voice_profile_id"):
        voice_profile_id = str(meta["voice_profile_id"])
    if (meta.get("fallback_voice") or "").strip():
        fb = str(meta["fallback_voice"]).strip()

    tts_meta = meta.get("tts")
    if isinstance(tts_meta, dict):
        if (tts_meta.get("provider_voice_id") or "").strip():
            provider_voice_id = str(tts_meta["provider_voice_id"]).strip()
            voice_mode = "custom"
        if tts_meta.get("voice_profile_id"):
            voice_profile_id = str(tts_meta["voice_profile_id"])
        if (tts_meta.get("fallback_voice") or "").strip():
            fb = str(tts_meta["fallback_voice"]).strip()
        if tts_meta.get("voice_mode") in ("preset", "custom"):
            voice_mode = str(tts_meta["voice_mode"])

    preset = resolve_tts_config(persona_id, language=language)
    cfg: dict[str, str] = {
        "voice_mode": voice_mode,
        "lang": language,
        "voice": preset.get("voice") or fb,
        "fallback_voice": fb,
    }
    if provider_voice_id:
        cfg["provider_voice_id"] = provider_voice_id
        cfg["voice_id"] = provider_voice_id
        cfg["voice_mode"] = "custom"
    if voice_profile_id:
        cfg["voice_profile_id"] = voice_profile_id

    return cfg
