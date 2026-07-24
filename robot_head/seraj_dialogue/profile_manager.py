from __future__ import annotations

import copy
from typing import Any

from . import config
from .models import (
    AudienceHint, EvidenceSignal, Observation, ObservationType,
    TemporaryVisitorProfile, utc_now,
)


class ProfileManager:
    ALLOWED_SCOPES = {"session", "current_topic", "current_answer"}

    def update(
        self, profile: TemporaryVisitorProfile, observations: list[Observation]
    ) -> tuple[TemporaryVisitorProfile, list[Observation], dict[str, Any]]:
        candidate = copy.deepcopy(profile)
        accepted: list[Observation] = []
        rejected = 0
        changes: list[dict[str, Any]] = []
        try:
            for obs in observations:
                if not self._valid(obs):
                    rejected += 1
                    continue
                accepted.append(obs)
                change = self._apply(candidate, obs)
                if change:
                    changes.append(change)
            candidate.updated_at = utc_now()
            return candidate, accepted, {"changes": changes, "rejected": rejected}
        except Exception as exc:
            return profile, [], {"changes": [], "rejected": len(observations), "error": str(exc)}

    def _apply(self, profile: TemporaryVisitorProfile, obs: Observation) -> dict[str, Any] | None:
        if obs.type == ObservationType.TOPIC_SIGNAL:
            if obs.key not in profile.recent_topics:
                profile.recent_topics.append(obs.key)
                profile.recent_topics = profile.recent_topics[-6:]
            return {"category": "recent_topics", "key": obs.key}
        if obs.type == ObservationType.AUDIENCE_HINT:
            old = profile.audience_hints.get(obs.key)
            evidence = list(old.evidence) if old else []
            if obs.evidence_text not in evidence:
                evidence.append(obs.evidence_text)
            profile.audience_hints[obs.key] = AudienceHint(
                confidence=max(old.confidence if old else 0.0, obs.confidence),
                explicit=bool(obs.explicit or (old.explicit if old else False)),
                evidence=evidence[-config.MAX_EVIDENCE_HISTORY:],
            )
            return {"category": "audience_hints", "key": obs.key}
        if obs.type == ObservationType.NEGATIVE_PREFERENCE:
            # Context-local negatives are retained as evidence but do not erase global interests.
            if obs.scope != "session":
                return {"category": "contextual_negative", "key": obs.key}
            mapping = profile.interests
            signal = mapping.get(obs.key)
            if signal:
                signal.score = max(0.0, signal.score - config.CONTRADICTION_WEIGHT)
            return {"category": "interests", "key": obs.key, "negative": True}

        mapping = self._mapping(profile, obs.type)
        if mapping is None:
            return None
        signal = mapping.setdefault(obs.key, EvidenceSignal())
        duplicate = obs.evidence_text in signal.evidence
        if not duplicate:
            weight = config.EXPLICIT_EVIDENCE_WEIGHT if obs.explicit else config.INFERRED_EVIDENCE_WEIGHT
            increment = weight * obs.confidence * (1.0 - signal.score)
            signal.score = min(1.0, max(0.0, signal.score + increment))
            signal.confidence = min(1.0, max(signal.confidence, obs.confidence))
            signal.evidence_count += 1
            signal.last_updated_turn = obs.source_turn
            signal.evidence.append(obs.evidence_text)
            signal.evidence = signal.evidence[-config.MAX_EVIDENCE_HISTORY:]
        return {"category": obs.type.value, "key": obs.key, "duplicate": duplicate, "score": signal.score}

    @staticmethod
    def _mapping(profile, kind):
        return {
            ObservationType.INTEREST: profile.interests,
            ObservationType.EXPLANATION_PREFERENCE: profile.explanation_preferences,
            ObservationType.INTERACTION_PREFERENCE: profile.interaction_preferences,
        }.get(kind)

    def _valid(self, obs: Observation) -> bool:
        return (
            isinstance(obs, Observation)
            and bool(obs.key)
            and isinstance(obs.confidence, (int, float))
            and 0.0 <= float(obs.confidence) <= 1.0
            and obs.scope in self.ALLOWED_SCOPES
            and isinstance(obs.source_turn, int)
            and obs.source_turn > 0
        )

    @staticmethod
    def summary(profile: TemporaryVisitorProfile) -> dict[str, Any]:
        def scores(items):
            return {
                key: round(value.score, 3)
                for key, value in items.items()
                if value.score >= 0.05
            }
        return {
            "interests": scores(profile.interests),
            "explanation_preferences": scores(profile.explanation_preferences),
            "interaction_preferences": scores(profile.interaction_preferences),
            "audience_hints": {
                key: {"confidence": round(value.confidence, 3), "explicit": value.explicit}
                for key, value in profile.audience_hints.items()
            },
            "recent_topics": list(profile.recent_topics),
        }

