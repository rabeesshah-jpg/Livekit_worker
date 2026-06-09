"""Optional call event persistence to shared Postgres (no Django)."""

from __future__ import annotations

import json
import logging
import os
from typing import Any

logger = logging.getLogger("worker.db.events")


def _database_url() -> str:
    return (os.environ.get("DATABASE_URL") or "").strip()


def fetch_session_by_room(room_name: str) -> Any | None:
    """Return SessionSnapshot or None. Failure-safe."""
    from worker.lib.voice_config import SessionSnapshot

    url = _database_url()
    if not url or not room_name:
        return None
    try:
        import psycopg2
        from psycopg2.extras import RealDictCursor

        with psycopg2.connect(url) as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(
                    """
                    SELECT
                        s.id,
                        s.room_name,
                        s.persona_id,
                        s.language,
                        s.system_prompt,
                        s.voice_mode,
                        s.provider_voice_id,
                        s.fallback_voice,
                        s.voice_profile_id,
                        vp.provider_voice_id AS voice_profile_provider_voice_id
                    FROM calls_callsession s
                    LEFT JOIN calls_voiceprofile vp ON s.voice_profile_id = vp.id
                    WHERE s.room_name = %s
                    LIMIT 1
                    """,
                    (room_name,),
                )
                row = cur.fetchone()
        if not row:
            return None
        return SessionSnapshot(
            id=str(row["id"]),
            room_name=row["room_name"],
            persona_id=row.get("persona_id") or "",
            language=row.get("language") or "en",
            system_prompt=row.get("system_prompt") or "",
            voice_mode=row.get("voice_mode") or "preset",
            provider_voice_id=row.get("provider_voice_id") or "",
            fallback_voice=row.get("fallback_voice") or "",
            voice_profile_id=str(row["voice_profile_id"]) if row.get("voice_profile_id") else None,
            voice_profile_provider_voice_id=row.get("voice_profile_provider_voice_id") or "",
        )
    except Exception as exc:
        logger.warning("DB session lookup failed for room=%s: %s", room_name, exc)
        return None


def _persist_call_event_sync(room_name: str, event_type: str, payload: dict | None) -> None:
    url = _database_url()
    if not url:
        return
    try:
        import psycopg2

        with psycopg2.connect(url) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT id FROM calls_callsession WHERE room_name = %s LIMIT 1",
                    (room_name,),
                )
                row = cur.fetchone()
                if not row:
                    return
                session_id = row[0]
                cur.execute(
                    """
                    INSERT INTO calls_callevent (session_id, event_type, payload, created_at)
                    VALUES (%s, %s, %s::jsonb, NOW())
                    """,
                    (session_id, event_type, json.dumps(payload or {})),
                )
            conn.commit()
    except Exception as exc:
        logger.warning("Could not persist call event %s: %s", event_type, exc)


async def log_call_event(
    room_name: str, event_type: str, payload: dict | None = None
) -> None:
    import asyncio

    try:
        await asyncio.to_thread(_persist_call_event_sync, room_name, event_type, payload)
    except Exception as exc:
        logger.warning("Could not persist call event %s: %s", event_type, exc)
