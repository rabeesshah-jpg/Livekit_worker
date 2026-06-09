#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

if [[ -f .env ]]; then
  set -a
  # shellcheck disable=SC1091
  source .env
  set +a
fi

export WORKER_ENV="${WORKER_ENV:-runpod}"
export WORKER_CPU_ONLY="${WORKER_CPU_ONLY:-true}"
export CUDA_VISIBLE_DEVICES=""

if [[ -f .venv/bin/activate ]]; then
  # shellcheck disable=SC1091
  source .venv/bin/activate
fi

python - <<'PY'
import os
from worker.settings import setup_paths

setup_paths()
from worker.settings import (
    cuda_visible_devices,
    database_url_configured,
    deepgram_configured,
    livekit_configured,
    openrouter_configured,
    resolve_tts_base_url,
    resolve_tts_health_url,
    worker_cpu_only,
    worker_env,
)
from worker.providers.tts import probe_health_sync

print("worker_env:", worker_env())
print("worker_cpu_only:", worker_cpu_only())
print("cuda_visible_devices:", repr(cuda_visible_devices()))
print("livekit_configured:", livekit_configured())
print("deepgram_configured:", deepgram_configured())
print("openrouter_configured:", openrouter_configured())
print("database_url_configured:", database_url_configured())
print("tts_base_url:", resolve_tts_base_url())
print("tts_health_url:", resolve_tts_health_url())
health = probe_health_sync()
print("tts_health_check:", "pass" if health.get("ok") else "fail")
if not health.get("ok"):
    print("  detail:", health)
missing = []
if not livekit_configured():
    missing.append("LIVEKIT_*")
if not deepgram_configured():
    missing.append("DEEPGRAM_API_KEY")
if not openrouter_configured():
    missing.append("OPENROUTER_API_KEY")
if missing:
    print("WARN missing:", ", ".join(missing))
else:
    print("smoke_test_env: OK")
PY
