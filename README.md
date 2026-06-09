# runpod_livekit_worker

CPU-only **LiveKit voice worker** for RunPod 4090 instances. Handles realtime STT → LLM → TTS while the TTS server uses GPU separately.

## Purpose

This package runs on RunPod alongside `voiceLead-TTS` and connects to **LiveKit Cloud**. It does **not** include Django, React, or the TTS server.

## Architecture

```
React → Django API → LiveKit Cloud → this worker (RunPod, CPU)
                                              ↓ HTTP
                                    TTS @ 127.0.0.1:7788 (GPU)
```

| Component | Location |
|-----------|----------|
| LiveKit worker | This repo |
| Deepgram STT | Remote API |
| OpenRouter LLM | Remote API |
| TTS synthesis | Local HTTP `http://127.0.0.1:7788` |
| Session DB writes | Optional via `DATABASE_URL` |

## What this repo contains

- LiveKit agent worker and realtime pipeline
- Deepgram / OpenRouter / HTTP TTS clients
- Data-channel transcript and latency events
- Optional Postgres call-event logging

## What this repo does NOT contain

- Django API (`voice_agent_backend/`)
- React frontend (`voice_agent_frontend/`)
- TTS server (`TTS/voiceLead-TTS/`)

## Setup

```bash
cd runpod_livekit_worker
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # fill secrets
```

## Local smoke test

```bash
./scripts/smoke_test_env.sh
./scripts/check_tts.sh          # requires TTS running
python -m worker.main --help
```

## RunPod

See [docs/RUNPOD_WORKER_SETUP.md](docs/RUNPOD_WORKER_SETUP.md).

## Push as separate GitHub repo

```bash
cd runpod_livekit_worker
git init
git add .
git commit -m "Initial RunPod LiveKit worker"
git remote add origin git@github.com:YOUR_ORG/runpod_livekit_worker.git
git push -u origin main
```

## Clone on RunPod

```bash
cd /workspace
git clone git@github.com:YOUR_ORG/runpod_livekit_worker.git
cd runpod_livekit_worker
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```
