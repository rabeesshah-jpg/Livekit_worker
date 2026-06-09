"""RunPod LiveKit worker environment and runtime policy."""

from __future__ import annotations

import logging
import os
from pathlib import Path

DEFAULT_RUNPOD_TTS_BASE = "http://127.0.0.1:7788"
DEFAULT_TTS_HEALTH_PATH = "/v1/health"
_RUNPOD_REMOTE_STT = "deepgram"


def _env(name: str, default: str = "") -> str:
    return (os.environ.get(name) or default).strip()


def worker_env() -> str:
    return _env("WORKER_ENV", "local")


def is_runpod_worker() -> bool:
    return worker_env() == "runpod"


def worker_cpu_only() -> bool:
    raw = _env("WORKER_CPU_ONLY").lower()
    if raw in ("1", "true", "yes", "on"):
        return True
    if raw in ("0", "false", "no", "off"):
        return False
    return is_runpod_worker()


def cuda_visible_devices() -> str:
    return os.environ.get("CUDA_VISIBLE_DEVICES", "")


def database_url_configured() -> bool:
    return bool(_env("DATABASE_URL"))


def resolve_openrouter_model(default: str = "openai/gpt-4o-mini") -> str:
    return (
        _env("OPENROUTER_MODEL")
        or _env("VOICE_AGENT_LLM_MODEL")
        or default
    )


def resolve_tts_base_url() -> str:
    explicit = _env("TTS_BASE_URL") or _env("CHATTERBOX_TTS_URL")
    if explicit:
        return explicit.rstrip("/")
    return DEFAULT_RUNPOD_TTS_BASE


def resolve_tts_health_url() -> str:
    explicit = _env("TTS_HEALTH_URL")
    if explicit:
        return explicit.rstrip("/")
    return f"{resolve_tts_base_url()}{DEFAULT_TTS_HEALTH_PATH}"


def resolve_tts_voice(default: str = "M1") -> str:
    return _env("TTS_VOICE", default) or default


def resolve_tts_language(default: str = "en") -> str:
    return _env("TTS_LANGUAGE") or _env("TTS_LANG", default) or default


def livekit_configured() -> bool:
    return bool(_env("LIVEKIT_URL") and _env("LIVEKIT_API_KEY") and _env("LIVEKIT_API_SECRET"))


def deepgram_configured() -> bool:
    return _env("STT_PROVIDER", _RUNPOD_REMOTE_STT) == _RUNPOD_REMOTE_STT and bool(
        _env("DEEPGRAM_API_KEY")
    )


def openrouter_configured() -> bool:
    return bool(_env("OPENROUTER_API_KEY"))


def deepgram_remote_client() -> bool:
    return deepgram_configured()


def openrouter_remote_client() -> bool:
    return openrouter_configured()


def tts_health_check_label(ok: bool | None) -> str:
    if ok is True:
        return "pass"
    if ok is False:
        return "fail"
    return "unknown"


def enforce_worker_runtime_policy() -> None:
    """CPU-only + remote Deepgram for RunPod (this process only)."""
    if is_runpod_worker():
        prior = _env("STT_PROVIDER")
        if prior and prior != _RUNPOD_REMOTE_STT:
            logging.getLogger("worker.settings").warning(
                "RunPod worker overrides STT_PROVIDER=%r -> %r",
                prior,
                _RUNPOD_REMOTE_STT,
            )
        os.environ["STT_PROVIDER"] = _RUNPOD_REMOTE_STT

    if not worker_cpu_only():
        return

    os.environ["CUDA_VISIBLE_DEVICES"] = ""
    os.environ.setdefault("WORKER_CPU_ONLY", "true")


def setup_paths() -> Path:
    """Ensure worker package and agent subpackage are importable."""
    import sys

    root = Path(__file__).resolve().parent.parent
    pkg = Path(__file__).resolve().parent
    for p in (str(root), str(pkg)):
        if p not in sys.path:
            sys.path.insert(0, p)
    return root


def setup_logging(root: Path) -> Path:
    from worker.config.logging_setup import setup_worker_logging

    return setup_worker_logging(root)
