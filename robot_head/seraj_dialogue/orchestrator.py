from __future__ import annotations

import time
from pathlib import Path
from typing import Callable

from . import config
from .arabic_normalizer import ArabicNormalizer
from .clarification_manager import ClarificationManager
from .detail_detector import RequestedDetailDetector
from .dialogue_stage_manager import DialogueStageManager
from .intent_classifier import IntentClassifier
from .knowledge_registry import KnowledgeRegistry
from .models import (
    BusyState, ClarificationOption, DialogueStage, DialogueTurnResult, Intent,
    PendingClarification, SessionAction, SessionEndResult, SessionState,
    TopicType, utc_now,
)
from .observation_extractor import ObservationExtractor
from .profile_manager import ProfileManager
from .session_ending_detector import SessionEndingDetector
from .session_manager import SessionManager
from .topic_extractor import TopicExtractor


class SerajDialogueOrchestrator:
    def __init__(
        self,
        robot_head_dir: Path | None = None,
        clock: Callable[[], float] = time.monotonic,
        warning_seconds: float = config.SESSION_IDLE_WARNING_SECONDS,
        end_seconds: float = config.SESSION_IDLE_END_SECONDS,
        cleanup_stale: bool = True,
    ):
        self.clock = clock
        self.warning_seconds = warning_seconds
        self.end_seconds = end_seconds
        self.registry = KnowledgeRegistry(robot_head_dir)
        self.normalizer = ArabicNormalizer()
        self.detail_detector = RequestedDetailDetector()
        self.topic_extractor = TopicExtractor(self.registry)
        self.intent_classifier = IntentClassifier(self.registry, self.detail_detector)
        self.clarification_manager = ClarificationManager()
        self.observation_extractor = ObservationExtractor()
        self.profile_manager = ProfileManager()
        self.stage_manager = DialogueStageManager()
        self.ending_detector = SessionEndingDetector()
        self.session_manager = SessionManager(robot_head_dir, clock)
        if cleanup_stale:
            self.session_manager.cleanup_stale_temp_profiles()

    def start_session(self) -> SessionState:
        return self.session_manager.start_session()

    def process_turn(self, session_id: str, text: str) -> DialogueTurnResult:
        original, normalized = self.normalizer.normalize(text)
        if not normalized:
            raise ValueError("Empty text does not create or increment a session turn")
        session = self.session_manager.get(session_id)
        session.current_busy_state = BusyState.PROCESSING
        session.current_intent = None
        next_turn = session.turn_count + 1
        warnings: list[str] = []
        previous_intent = session.previous_intent
        previous_topic = session.current_topic
        had_pending = bool(
            session.pending_clarification
            and session.pending_clarification.awaiting_clarification
        )

        ending = self.ending_detector.detect(normalized)
        if ending.should_end:
            previous_stage = session.current_stage
            profile_summary = self.profile_manager.summary(session.temporary_profile)
            end_result = self.end_session(session_id, "explicit_closing")
            return DialogueTurnResult(
                session_id, next_turn, original, normalized,
                Intent.CLARIFICATION_REQUIRED, 1.0, session.current_topic,
                session.current_topic_type, None, None, False, None, [],
                [], [], {}, profile_summary, previous_stage, DialogueStage.CLOSING,
                "strong explicit closing", "SPEAK_FAREWELL", True,
                "explicit_closing", "شكرا لزيارتك. إلى اللقاء!", end_result.warnings,
            )
        if ending.clarification_question:
            return self._ambiguous_closing_result(session, original, normalized, ending.clarification_question)

        previous_stage = session.current_stage
        pending = session.pending_clarification
        topic, topic_type, _ = self.topic_extractor.extract(
            normalized, session.current_topic, session.current_topic_type, pending
        )

        # Classify the current utterance on its own first so a strong new intent
        # can supersede stale clarification state.
        fresh = self.intent_classifier.classify(
            normalized, session.previous_intent, session.current_topic, None, topic_type
        )
        if fresh.intent == Intent.SERAJ_IDENTITY:
            topic = "seraj_identity"
            topic_type = TopicType.MUSEUM
        elif fresh.intent == Intent.MUSEUM_GENERAL:
            topic = fresh.resolved_detail or "المتحف"
            topic_type = TopicType.MUSEUM
        elif fresh.intent == Intent.ARTIFACT:
            matched_artifact = self.registry.find_artifact(normalized)
            if matched_artifact:
                topic = matched_artifact.original_name
                topic_type = TopicType.ARTIFACT
            elif topic_type != TopicType.ARTIFACT:
                known_names = {
                    record.original_name for record in self.registry.artifact_index
                }
                recent_artifact = next(
                    (
                        candidate for candidate in reversed(session.recent_topics)
                        if candidate in known_names
                    ),
                    None,
                )
                topic = recent_artifact or "artifact_request"
                topic_type = TopicType.ARTIFACT

        # The classifier has priority over stale clarification state. Any clear
        # new intent clears the pending question before reply resolution.
        pending_overridden = bool(
            pending and fresh.intent != Intent.CLARIFICATION_REQUIRED
        )
        if pending_overridden:
            session.pending_clarification = None
            pending = None
            fresh.reason = f"{fresh.reason}; strong current-turn intent overrode pending clarification"

        resolved_option = None
        if pending and fresh.intent == Intent.CLARIFICATION_REQUIRED:
            resolved_option = self.clarification_manager.resolve(pending, normalized)
            if resolved_option:
                if resolved_option.id == "end_session":
                    profile_summary = self.profile_manager.summary(session.temporary_profile)
                    end_result = self.end_session(session_id, "confirmed_closing")
                    return DialogueTurnResult(
                        session_id, next_turn, original, normalized,
                        Intent.CLARIFICATION_REQUIRED, 1.0, session.current_topic,
                        session.current_topic_type, None, None, False, None, [],
                        [], [], {}, profile_summary, previous_stage, DialogueStage.CLOSING,
                        "visitor confirmed ambiguous closing", "SPEAK_FAREWELL", True,
                        "confirmed_closing", "شكرا لزيارتك. إلى اللقاء!", end_result.warnings,
                    )
                if resolved_option.id == "continue_session":
                    session.pending_clarification = None
                    fresh.intent = Intent.CLARIFICATION_REQUIRED
                    fresh.target_file = None
                    fresh.reason = "visitor chose to continue after ambiguous closing"
                    resolved_option = None
                    pending = None
                else:
                    intent = (
                        Intent.ARTIFACT
                        if resolved_option.id.startswith("artifact_")
                        else Intent.MUSEUM_GENERAL
                    )
                    fresh.intent = intent
                    fresh.resolved_detail = resolved_option.id
                    fresh.target_file = self.registry.target_for(intent)
                    fresh.confidence = max(fresh.confidence, 0.9)
                    fresh.reason = "pending clarification reply resolved"
                    topic = pending.topic or topic
                    topic_type = pending.topic_type
                    session.pending_clarification = None
            else:
                pending.resolution_attempts += 1

        observations = []
        try:
            observations = self.observation_extractor.extract(normalized, next_turn, topic)
        except Exception as exc:
            warnings.append(f"Observation extraction failed: {exc}")
        updated_profile, accepted, changes = self.profile_manager.update(
            session.temporary_profile, observations
        )
        session.temporary_profile = updated_profile
        try:
            self.session_manager.persist_profile(updated_profile)
        except Exception as exc:
            warnings.append(f"Temporary profile persistence failed: {exc}")

        intro_discovery = (
            previous_stage == DialogueStage.SESSION_OPENING
            and self._is_discovery_utterance(normalized)
        )
        if intro_discovery:
            fresh.intent = Intent.CLARIFICATION_REQUIRED
            fresh.target_file = None
            fresh.resolved_detail = None
            fresh.reason = "opening utterance records visitor interests before routing"
        clarification = None
        if fresh.intent == Intent.CLARIFICATION_REQUIRED and not intro_discovery:
            clarification = self.clarification_manager.create(topic, topic_type, normalized, next_turn)
            session.pending_clarification = clarification

        if intro_discovery:
            current_stage = DialogueStage.DISCOVERY
            transition_reason = "opening visitor interests discovered"
        else:
            try:
                current_stage, transition_reason = self.stage_manager.transition(
                    previous_stage, fresh.intent, normalized, resolved_option is not None
                )
            except Exception as exc:
                current_stage = previous_stage
                transition_reason = "stage transition failed; previous stage retained"
                warnings.append(str(exc))

        session.turn_count = next_turn
        session.previous_stage = previous_stage
        session.current_stage = current_stage
        session.current_intent = fresh.intent
        session.previous_intent = session.current_intent
        if topic:
            session.current_topic = topic
            session.current_topic_type = topic_type
            if topic not in session.recent_topics:
                session.recent_topics.append(topic)
                session.recent_topics = session.recent_topics[-6:]
        session.last_activity_monotonic = self.clock()
        session.inactivity_warning_sent = False
        session.current_busy_state = (
            BusyState.CLARIFICATION_PROCESSING if clarification else BusyState.GENERATING_RESPONSE
        )
        session.updated_at = utc_now()

        clarification_needed = clarification is not None or intro_discovery
        clarification_question = (
            clarification.question if clarification
            else "ما الموضوع الذي تود أن نبدأ به: قطعة أثرية أم المتحف؟"
            if intro_discovery else None
        )
        clarification_options = clarification.options if clarification else []
        action = "ASK_CLARIFICATION" if clarification_needed else "CONTINUE_RAG"
        return DialogueTurnResult(
            session_id, next_turn, original, normalized, fresh.intent, fresh.confidence,
            topic, topic_type, fresh.resolved_detail, fresh.target_file,
            clarification_needed, clarification_question, clarification_options,
            observations, accepted, changes, self.profile_manager.summary(updated_profile),
            previous_stage, current_stage, transition_reason, action,
            warnings=warnings,
            previous_intent=previous_intent,
            previous_topic=previous_topic,
            had_pending_clarification=had_pending,
            artifact_score=fresh.artifact_score,
            museum_score=fresh.museum_score,
            identity_score=fresh.identity_score,
            matched_artifact_signals=fresh.matched_artifact_signals,
            matched_museum_signals=fresh.matched_museum_signals,
            matched_identity_signals=fresh.matched_identity_signals,
            routing_reason=fresh.reason,
            pending_clarification_overridden=pending_overridden,
        )

    def set_busy_state(self, session_id: str, state: BusyState) -> None:
        self.session_manager.set_busy_state(session_id, state)

    def mark_system_response_complete(self, session_id: str) -> None:
        self.session_manager.mark_response_complete(session_id)

    def check_inactivity(self, session_id: str) -> SessionAction | None:
        session = self.session_manager.get(session_id)
        protected = {
            BusyState.PROCESSING, BusyState.GENERATING_RESPONSE, BusyState.SPEAKING,
            BusyState.PLAYBACK, BusyState.CLARIFICATION_PROCESSING, BusyState.LISTENING,
        }
        if session.current_busy_state in protected:
            return None
        elapsed = self.clock() - session.last_activity_monotonic
        if elapsed >= self.end_seconds:
            result = self.end_session(session_id, "inactivity_timeout")
            return SessionAction("END_SESSION", session_id, reason=result.reason)
        if elapsed >= self.warning_seconds and not session.inactivity_warning_sent:
            session.inactivity_warning_sent = True
            return SessionAction(
                "WARN_INACTIVITY", session_id,
                "هل ترغب في معرفة شيء آخر قبل أن أنهي الجلسة؟",
            )
        return None

    def end_session(self, session_id: str, reason: str) -> SessionEndResult:
        return self.session_manager.end_session(session_id, reason)

    def reset_session(self, session_id: str) -> SessionState:
        return self.session_manager.reset_session(session_id)

    def cleanup_stale_temp_profiles(self) -> list[Path]:
        return self.session_manager.cleanup_stale_temp_profiles()

    def _ambiguous_closing_result(
        self, session, original: str, normalized: str, question: str
    ) -> DialogueTurnResult:
        previous = session.current_stage
        session.turn_count += 1
        session.previous_stage = previous
        session.current_stage = DialogueStage.CLARIFICATION
        session.last_activity_monotonic = self.clock()
        session.current_busy_state = BusyState.CLARIFICATION_PROCESSING
        options = [
            ClarificationOption("end_session", "انتهت جولتي", ["نعم", "انتهيت"]),
            ClarificationOption("continue_session", "أرغب في المتابعة", ["لا", "متابعة"]),
        ]
        session.pending_clarification = PendingClarification(
            True, session.current_topic, session.current_topic_type,
            "closing_confirmation", question, options, session.turn_count,
        )
        return DialogueTurnResult(
            session.session_id, session.turn_count, original, normalized,
            Intent.CLARIFICATION_REQUIRED, 0.5, session.current_topic,
            session.current_topic_type, None, None, True, question,
            options,
            [], [], {}, self.profile_manager.summary(session.temporary_profile),
            previous, DialogueStage.CLARIFICATION, "ambiguous closing needs confirmation",
            "ASK_CLARIFICATION",
        )

    @staticmethod
    def _is_discovery_utterance(text: str) -> bool:
        return any(x in text for x in ("احب", "أحب", "اهتم", "مهتم", "انا طالب", "انا باحث"))
