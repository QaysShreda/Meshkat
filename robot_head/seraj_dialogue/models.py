from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Any


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class Intent(str, Enum):
    SERAJ_IDENTITY = "SERAJ_IDENTITY"
    ARTIFACT = "ARTIFACT"
    MUSEUM_GENERAL = "MUSEUM_GENERAL"
    CLARIFICATION_REQUIRED = "CLARIFICATION_REQUIRED"


class TopicType(str, Enum):
    ARTIFACT = "artifact"
    MUSEUM = "museum"
    UNKNOWN = "unknown"


class DialogueStage(str, Enum):
    SESSION_OPENING = "SESSION_OPENING"
    DISCOVERY = "DISCOVERY"
    INFORMATION_REQUEST = "INFORMATION_REQUEST"
    CLARIFICATION = "CLARIFICATION"
    DEEPENING = "DEEPENING"
    COMPARISON = "COMPARISON"
    RECOMMENDATION = "RECOMMENDATION"
    RECEPTION_SUPPORT = "RECEPTION_SUPPORT"
    CLOSING = "CLOSING"


class BusyState(str, Enum):
    IDLE = "IDLE"
    LISTENING = "LISTENING"
    PROCESSING = "PROCESSING"
    GENERATING_RESPONSE = "GENERATING_RESPONSE"
    SPEAKING = "SPEAKING"
    PLAYBACK = "PLAYBACK"
    CLARIFICATION_PROCESSING = "CLARIFICATION_PROCESSING"


class ObservationType(str, Enum):
    INTEREST = "INTEREST"
    EXPLANATION_PREFERENCE = "EXPLANATION_PREFERENCE"
    INTERACTION_PREFERENCE = "INTERACTION_PREFERENCE"
    AUDIENCE_HINT = "AUDIENCE_HINT"
    EXPLICIT_FACT = "EXPLICIT_FACT"
    TOPIC_SIGNAL = "TOPIC_SIGNAL"
    CORRECTION = "CORRECTION"
    NEGATIVE_PREFERENCE = "NEGATIVE_PREFERENCE"


@dataclass(frozen=True)
class ArtifactRecord:
    original_name: str
    normalized_name: str
    aliases: tuple[str, ...]
    normalized_aliases: tuple[str, ...]
    source_heading: str


@dataclass
class ClarificationOption:
    id: str
    label: str
    aliases: list[str]


@dataclass
class PendingClarification:
    awaiting_clarification: bool
    topic: str | None
    topic_type: TopicType
    clarification_type: str
    question: str
    options: list[ClarificationOption]
    created_turn: int
    resolution_attempts: int = 0


@dataclass
class Observation:
    type: ObservationType
    key: str
    value: Any
    confidence: float
    explicit: bool
    evidence_text: str
    source_turn: int
    scope: str = "session"


@dataclass
class EvidenceSignal:
    score: float = 0.0
    confidence: float = 0.0
    evidence_count: int = 0
    last_updated_turn: int = 0
    evidence: list[str] = field(default_factory=list)


@dataclass
class AudienceHint:
    confidence: float
    explicit: bool
    evidence: list[str] = field(default_factory=list)


@dataclass
class TemporaryVisitorProfile:
    session_id: str
    created_at: str = field(default_factory=utc_now)
    updated_at: str = field(default_factory=utc_now)
    interests: dict[str, EvidenceSignal] = field(default_factory=dict)
    explanation_preferences: dict[str, EvidenceSignal] = field(default_factory=dict)
    interaction_preferences: dict[str, EvidenceSignal] = field(default_factory=dict)
    audience_hints: dict[str, AudienceHint] = field(default_factory=dict)
    recent_topics: list[str] = field(default_factory=list)
    explicit_useful_facts: list[str] = field(default_factory=list)
    unresolved_hypotheses: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class SessionState:
    session_id: str
    started_at: str
    updated_at: str
    active: bool
    turn_count: int
    current_stage: DialogueStage
    previous_stage: DialogueStage | None
    current_topic: str | None
    current_topic_type: TopicType
    recent_topics: list[str]
    previous_intent: Intent | None
    current_intent: Intent | None
    pending_clarification: PendingClarification | None
    temporary_profile: TemporaryVisitorProfile
    last_activity_monotonic: float
    inactivity_warning_sent: bool
    current_busy_state: BusyState
    end_reason: str | None


@dataclass
class ClassificationResult:
    intent: Intent
    confidence: float
    artifact_score: float
    museum_score: float
    identity_score: float
    matched_signals: list[str]
    matched_artifact_signals: list[str]
    matched_museum_signals: list[str]
    matched_identity_signals: list[str]
    reason: str
    target_file: Path | None
    resolved_detail: str | None = None
    matched_artifact: str | None = None


@dataclass
class DialogueTurnResult:
    session_id: str
    turn_number: int
    original_text: str
    normalized_text: str
    intent: Intent
    intent_confidence: float
    topic: str | None
    topic_type: TopicType
    resolved_detail: str | None
    target_file: Path | None
    clarification_needed: bool
    clarification_question: str | None
    clarification_options: list[ClarificationOption]
    observations_detected: list[Observation]
    observations_accepted: list[Observation]
    profile_changes: dict[str, Any]
    profile_summary: dict[str, Any]
    previous_stage: DialogueStage | None
    current_stage: DialogueStage
    stage_transition_reason: str
    recommended_action: str
    session_should_end: bool = False
    session_end_reason: str | None = None
    farewell_message: str | None = None
    warnings: list[str] = field(default_factory=list)
    previous_intent: Intent | None = None
    previous_topic: str | None = None
    had_pending_clarification: bool = False
    artifact_score: float = 0.0
    museum_score: float = 0.0
    identity_score: float = 0.0
    matched_artifact_signals: list[str] = field(default_factory=list)
    matched_museum_signals: list[str] = field(default_factory=list)
    matched_identity_signals: list[str] = field(default_factory=list)
    routing_reason: str = ""
    pending_clarification_overridden: bool = False


@dataclass
class SessionAction:
    action: str
    session_id: str
    message: str | None = None
    reason: str | None = None


@dataclass
class SessionEndResult:
    session_id: str
    ended: bool
    reason: str
    profile_deleted: bool
    warnings: list[str] = field(default_factory=list)
