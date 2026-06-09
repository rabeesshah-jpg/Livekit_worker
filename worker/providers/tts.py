"""HTTP TTS client — local RunPod server at TTS_BASE_URL."""

from __future__ import annotations

import logging
import urllib.error
import urllib.request

from agent.pipeline.tts_factory import build_tts, get_tts_provider
from agent.pipeline.tts_http_pool import warmup_tts_connection_sync
from worker.settings import resolve_tts_base_url, resolve_tts_health_url, resolve_tts_language, resolve_tts_voice

logger = logging.getLogger("worker.providers.tts")


def probe_health_sync() -> dict:
    health_url = resolve_tts_health_url()
    try:
        with urllib.request.urlopen(health_url, timeout=10) as resp:
            body = resp.read().decode("utf-8", errors="replace")[:500]
            return {
                "ok": 200 <= resp.status < 300,
                "status": resp.status,
                "health_url": health_url,
                "body_preview": body,
            }
    except urllib.error.HTTPError as exc:
        return {"ok": False, "status": exc.code, "health_url": health_url, "error": str(exc)[:200]}
    except Exception as exc:
        return {"ok": False, "health_url": health_url, "error": str(exc)[:200]}


def check_on_startup() -> dict:
    base_url = resolve_tts_base_url()
    voice = resolve_tts_voice()
    lang = resolve_tts_language()
    health = probe_health_sync()
    if not base_url:
        return {"ok": False, "reason": "missing_url", "health": health}
    try:
        result = warmup_tts_connection_sync(base_url, voice=voice, lang=lang, force=False)
        return {**result, "health": health}
    except Exception as exc:
        logger.error("TTS warmup failed: %s", exc)
        return {"ok": False, "error": str(exc), "health": health}


def build_tts_client(**kwargs):
    return build_tts(**kwargs)


def provider_name() -> str:
    return get_tts_provider()
