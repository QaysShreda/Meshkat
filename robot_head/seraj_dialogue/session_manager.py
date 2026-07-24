from __future__ import annotations

import json
import os
import threading
import time
import uuid
from pathlib import Path
from typing import Callable

from . import config
from .models import (
    BusyState, DialogueStage, SessionEndResult, SessionState,
    TemporaryVisitorProfile, TopicType, utc_now,
)


class SessionManager:
    def __init__(
        self,
        robot_head_dir: Path | None = None,
        clock: Callable[[], float] = time.monotonic,
    ):
        self.robot_head_dir = Path(robot_head_dir or Path(__file__).resolve().parent.parent).resolve()
        self.profile_dir = self.robot_head_dir / "runtime" / "temp_profiles"
        self.profile_dir.mkdir(parents=True, exist_ok=True)
        self.clock = clock
        self._sessions: dict[str, SessionState] = {}
        self._lock = threading.RLock()

    def start_session(self) -> SessionState:
        session_id = uuid.uuid4().hex
        now = utc_now()
        profile = TemporaryVisitorProfile(session_id)
        state = SessionState(
            session_id, now, now, True, 0, DialogueStage.SESSION_OPENING, None,
            None, TopicType.UNKNOWN, [], None, None, None, profile, self.clock(),
            False, BusyState.IDLE, None,
        )
        with self._lock:
            self._sessions[session_id] = state
        try:
            self.persist_profile(profile)
        except OSError:
            # The session remains usable in memory; the orchestrator reports
            # later persistence failures on turn results.
            pass
        return state

    def get(self, session_id: str) -> SessionState:
        with self._lock:
            state = self._sessions.get(session_id)
        if state is None or not state.active:
            raise KeyError(f"No active Seraj session: {session_id}")
        return state

    def set_busy_state(self, session_id: str, state: BusyState) -> None:
        session = self.get(session_id)
        with self._lock:
            session.current_busy_state = BusyState(state)
            session.updated_at = utc_now()

    def mark_response_complete(self, session_id: str) -> None:
        session = self.get(session_id)
        with self._lock:
            session.current_busy_state = BusyState.IDLE
            session.last_activity_monotonic = self.clock()
            session.inactivity_warning_sent = False

    def end_session(self, session_id: str, reason: str) -> SessionEndResult:
        warnings: list[str] = []
        profile_deleted = False
        path = self.profile_path(session_id)
        with self._lock:
            state = self._sessions.pop(session_id, None)
            if state:
                state.active = False
                state.end_reason = reason
        try:
            if path.exists():
                path.unlink()
            profile_deleted = not path.exists()
        except OSError as exc:
            warnings.append(f"Could not delete temporary profile {path}: {exc}")
        return SessionEndResult(session_id, state is not None, reason, profile_deleted, warnings)

    def reset_session(self, session_id: str) -> SessionState:
        self.end_session(session_id, "reset")
        return self.start_session()

    def profile_path(self, session_id: str) -> Path:
        if not session_id.isalnum():
            raise ValueError("Invalid session ID")
        return self.profile_dir / f"visitor_{session_id}.json"

    def persist_profile(self, profile: TemporaryVisitorProfile) -> None:
        path = self.profile_path(profile.session_id)
        tmp = path.with_suffix(".tmp")
        payload = json.dumps(profile.to_dict(), ensure_ascii=False, indent=2)
        with tmp.open("w", encoding="utf-8") as handle:
            handle.write(payload)
            handle.flush()
            try:
                os.fsync(handle.fileno())
            except OSError:
                pass
        os.replace(tmp, path)

    def cleanup_stale_temp_profiles(self, max_age_seconds: float = config.STALE_PROFILE_SECONDS) -> list[Path]:
        removed = []
        cutoff = time.time() - max_age_seconds
        for path in self.profile_dir.glob("visitor_*.json"):
            if path.is_file() and path.stat().st_mtime < cutoff:
                path.unlink()
                removed.append(path)
        for path in self.profile_dir.glob("visitor_*.tmp"):
            if path.is_file() and path.stat().st_mtime < cutoff:
                path.unlink()
                removed.append(path)
        return removed
