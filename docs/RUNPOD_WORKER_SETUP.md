# RunPod Worker Setup

## Folder layout on RunPod

```
/workspace/voiceLead-TTS          # TTS server (GPU) — separate repo
/workspace/runpod_livekit_worker  # This worker (CPU-only)
```

## 1. Start TTS (GPU)

```bash
cd /workspace/voiceLead-TTS
source .venv/bin/activate
./scripts/start_tts_server.sh
```

TTS must show `CUDAExecutionProvider` in logs.

## 2. Verify TTS

```bash
curl http://127.0.0.1:7788/v1/health
```

Or from the worker repo:

```bash
cd /workspace/runpod_livekit_worker
./scripts/check_tts.sh
```

## 3. Configure worker

```bash
cd /workspace/runpod_livekit_worker
cp .env.example .env
```

Required:

- `LIVEKIT_URL`, `LIVEKIT_API_KEY`, `LIVEKIT_API_SECRET`
- `DEEPGRAM_API_KEY`
- `OPENROUTER_API_KEY`
- `TTS_BASE_URL=http://127.0.0.1:7788`

Optional:

- `DATABASE_URL` — shared Postgres with Django for call events

## 4. Start worker (CPU-only)

```bash
cd /workspace/runpod_livekit_worker
source .venv/bin/activate
./scripts/run_worker.sh
```

The script sets `CUDA_VISIBLE_DEVICES=""` **only for the worker process**. TTS keeps GPU access.

## 5. Verify worker logs

Look for:

```
worker_cpu_only=True
cuda_visible_devices=
deepgram_remote_client=True
openrouter_remote_client=True
tts_base_url=http://127.0.0.1:7788
tts_health_check=pass
runpod_worker_ready=True
```

## Process split

| Process | GPU | Command |
|---------|-----|---------|
| TTS | Yes | `voiceLead-TTS/scripts/start_tts_server.sh` |
| Worker | No | `runpod_livekit_worker/scripts/run_worker.sh` |

## Common mistakes

- Setting `CUDA_VISIBLE_DEVICES=""` in shell profile — breaks TTS GPU
- Using RunPod public IP for `TTS_BASE_URL` — use `127.0.0.1:7788`
- Starting worker before TTS — health check will fail
- Using `faster_whisper` on RunPod — worker forces `deepgram`

## Django side (outside RunPod)

Django creates LiveKit room/token/session. Register worker name `voice-agent` (or `VOICE_AGENT_NAME`) in LiveKit Cloud.
