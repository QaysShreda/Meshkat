import importlib
import os
import sys
import time
from pathlib import Path

import pytest

from seraj_dialogue import BusyState, DialogueStage, Intent, TopicType
from seraj_dialogue.arabic_normalizer import normalize_arabic
from seraj_dialogue.knowledge_registry import KnowledgeRegistry
from seraj_dialogue.models import Observation, ObservationType, TemporaryVisitorProfile
from seraj_dialogue.observation_extractor import ObservationExtractor
from seraj_dialogue.profile_manager import ProfileManager
from seraj_dialogue.session_ending_detector import SessionEndingDetector


def start(orchestrator):
    return orchestrator.start_session()


def test_knowledge_paths_are_relative_to_robot_head(robot_dir):
    registry = KnowledgeRegistry(robot_dir)
    assert registry.knowledge_dir == robot_dir.resolve() / "knowledge_base"


def test_artifacts_detected(robot_dir):
    assert KnowledgeRegistry(robot_dir).artifacts_path.is_file()


def test_museum_detected(robot_dir):
    assert KnowledgeRegistry(robot_dir).museum_path.is_file()


def test_old_moe_source_is_never_selected(robot_dir):
    registry = KnowledgeRegistry(robot_dir)
    assert all("moe_directory" not in str(registry.target_for(i)) for i in (Intent.ARTIFACT, Intent.MUSEUM_GENERAL))


def test_arabic_normalization():
    assert normalize_arabic("  إِلـى   الآثَار  ") == "الي الاثار"


def test_known_artifact_classification(orchestrator):
    s = start(orchestrator)
    result = orchestrator.process_turn(s.session_id, "ما أصل ثوب الجلاية؟")
    assert result.intent == Intent.ARTIFACT


def test_artifact_origin(orchestrator):
    s = start(orchestrator)
    result = orchestrator.process_turn(s.session_id, "ما أصل ثوب الجلاية؟")
    assert result.resolved_detail == "artifact_origin"


def test_museum_location(orchestrator):
    s = start(orchestrator)
    result = orchestrator.process_turn(s.session_id, "أين موقع المتحف؟")
    assert (result.intent, result.resolved_detail) == (Intent.MUSEUM_GENERAL, "museum_location")


def test_museum_hours(orchestrator):
    s = start(orchestrator)
    result = orchestrator.process_turn(s.session_id, "ما أوقات الزيارة؟")
    assert (result.intent, result.resolved_detail) == (Intent.MUSEUM_GENERAL, "museum_hours")


def test_vague_text_clarifies(orchestrator):
    s = start(orchestrator)
    result = orchestrator.process_turn(s.session_id, "أخبرني أكثر")
    assert result.intent == Intent.CLARIFICATION_REQUIRED and result.clarification_needed


def test_artifact_without_detail_clarifies(orchestrator):
    s = start(orchestrator)
    result = orchestrator.process_turn(s.session_id, "ثوب الجلاية")
    assert "أصل" in result.clarification_question


def test_general_museum_request_clarifies(orchestrator):
    s = start(orchestrator)
    result = orchestrator.process_turn(s.session_id, "أخبرني عن المتحف")
    assert result.clarification_needed and len(result.clarification_options) == 4


def test_short_clarification_reply_resolves(orchestrator):
    s = start(orchestrator)
    orchestrator.process_turn(s.session_id, "ثوب الجلاية")
    result = orchestrator.process_turn(s.session_id, "الأصل")
    assert (result.intent, result.resolved_detail) == (Intent.ARTIFACT, "artifact_origin")


def test_new_intent_overrides_pending(orchestrator):
    s = start(orchestrator)
    orchestrator.process_turn(s.session_id, "ثوب الجلاية")
    result = orchestrator.process_turn(s.session_id, "ما أوقات زيارة المتحف؟")
    assert result.intent == Intent.MUSEUM_GENERAL


def test_history_interest_detected():
    obs = ObservationExtractor().extract("أنا أحب التاريخ", 1)
    assert any(o.key == "history" for o in obs)


def test_architecture_and_engineering_detected_together():
    obs = ObservationExtractor().extract("أحب الهندسة وكيف بنيت المباني", 1)
    keys = {o.key for o in obs}
    assert {"architecture", "engineering"} <= keys


@pytest.mark.parametrize("text,key", [
    ("اختصر لي", "concise"),
    ("اشرح بالتفصيل", "detailed"),
    ("اشرحها ببساطة", "simplified"),
])
def test_explanation_preferences(text, key):
    obs = ObservationExtractor().extract(text, 1)
    assert any(o.key == key for o in obs)


def test_duplicate_evidence_not_duplicated():
    manager = ProfileManager()
    profile = TemporaryVisitorProfile("abc")
    obs = Observation(ObservationType.INTEREST, "history", 1, .9, True, "أحب التاريخ", 1)
    profile, _, _ = manager.update(profile, [obs])
    profile, _, _ = manager.update(profile, [obs])
    assert profile.interests["history"].evidence_count == 1


def test_repeated_distinct_evidence_strengthens_gradually():
    manager = ProfileManager()
    profile = TemporaryVisitorProfile("abc")
    first = Observation(ObservationType.INTEREST, "history", 1, .9, True, "أحب التاريخ", 1)
    second = Observation(ObservationType.INTEREST, "history", 1, .9, True, "التاريخ يهمني", 2)
    profile, _, _ = manager.update(profile, [first])
    old = profile.interests["history"].score
    profile, _, _ = manager.update(profile, [second])
    assert old < profile.interests["history"].score < 1


def test_scores_never_exceed_one():
    manager = ProfileManager()
    profile = TemporaryVisitorProfile("abc")
    for i in range(30):
        obs = Observation(ObservationType.INTEREST, "history", 1, 1, True, f"evidence {i}", i + 1)
        profile, _, _ = manager.update(profile, [obs])
    assert profile.interests["history"].score <= 1


def test_contextual_negative_does_not_erase_global_interest():
    manager = ProfileManager()
    profile = TemporaryVisitorProfile("abc")
    positive = Observation(ObservationType.INTEREST, "history", 1, .9, True, "أحب التاريخ", 1)
    negative = Observation(ObservationType.NEGATIVE_PREFERENCE, "history", 0, .9, True, "لا أريد التاريخ الآن", 2, "current_answer")
    profile, _, _ = manager.update(profile, [positive])
    old = profile.interests["history"].score
    profile, _, _ = manager.update(profile, [negative])
    assert profile.interests["history"].score == old


def test_session_context_persists(orchestrator):
    s = start(orchestrator)
    orchestrator.process_turn(s.session_id, "ما أصل ثوب الجلاية؟")
    result = orchestrator.process_turn(s.session_id, "كيف صنعت؟")
    assert result.topic_type == TopicType.ARTIFACT


def test_two_sessions_do_not_share_data(orchestrator):
    a, b = start(orchestrator), start(orchestrator)
    orchestrator.process_turn(a.session_id, "أنا أحب التاريخ")
    assert "history" not in b.temporary_profile.interests


def test_start_creates_temp_profile(orchestrator):
    s = start(orchestrator)
    assert orchestrator.session_manager.profile_path(s.session_id).exists()


def test_end_removes_temp_profile(orchestrator):
    s = start(orchestrator)
    path = orchestrator.session_manager.profile_path(s.session_id)
    orchestrator.end_session(s.session_id, "test")
    assert not path.exists()


def test_strong_closing_ends(orchestrator):
    s = start(orchestrator)
    result = orchestrator.process_turn(s.session_id, "هذا كل شيء")
    assert result.session_should_end and result.current_stage == DialogueStage.CLOSING


def test_polite_continuation_remains_active(orchestrator):
    s = start(orchestrator)
    result = orchestrator.process_turn(s.session_id, "شكرا لكن أين القاعة الرئيسية؟")
    assert not result.session_should_end and result.intent == Intent.MUSEUM_GENERAL


def test_ambiguous_closing_requests_confirmation(orchestrator):
    s = start(orchestrator)
    result = orchestrator.process_turn(s.session_id, "شكرا")
    assert result.clarification_needed and "انتهت جولتك" in result.clarification_question


def test_ambiguous_closing_confirmation_ends(orchestrator):
    s = start(orchestrator)
    orchestrator.process_turn(s.session_id, "شكرا")
    result = orchestrator.process_turn(s.session_id, "نعم")
    assert result.session_should_end and result.session_end_reason == "confirmed_closing"


def test_inactivity_warning_once(orchestrator, clock):
    s = start(orchestrator)
    clock.advance(2)
    assert orchestrator.check_inactivity(s.session_id).action == "WARN_INACTIVITY"
    assert orchestrator.check_inactivity(s.session_id) is None


def test_activity_resets_inactivity(orchestrator, clock):
    s = start(orchestrator)
    clock.advance(2)
    orchestrator.check_inactivity(s.session_id)
    orchestrator.process_turn(s.session_id, "ما موقع المتحف؟")
    orchestrator.mark_system_response_complete(s.session_id)
    assert orchestrator.check_inactivity(s.session_id) is None


def test_inactivity_timeout_ends(orchestrator, clock):
    s = start(orchestrator)
    clock.advance(4)
    assert orchestrator.check_inactivity(s.session_id).action == "END_SESSION"
    with pytest.raises(KeyError):
        orchestrator.session_manager.get(s.session_id)


@pytest.mark.parametrize("state", [
    BusyState.PROCESSING, BusyState.GENERATING_RESPONSE, BusyState.SPEAKING,
    BusyState.PLAYBACK, BusyState.CLARIFICATION_PROCESSING,
])
def test_busy_states_defer_timeout(orchestrator, clock, state):
    s = start(orchestrator)
    orchestrator.set_busy_state(s.session_id, state)
    clock.advance(10)
    assert orchestrator.check_inactivity(s.session_id) is None


def test_new_session_gets_new_id(orchestrator):
    assert start(orchestrator).session_id != start(orchestrator).session_id


def test_ended_profile_does_not_leak(orchestrator):
    old = start(orchestrator)
    orchestrator.process_turn(old.session_id, "أنا أحب التاريخ")
    orchestrator.end_session(old.session_id, "done")
    new = start(orchestrator)
    assert "history" not in new.temporary_profile.interests


def test_stale_cleanup_only_seraj_owned(orchestrator):
    directory = orchestrator.session_manager.profile_dir
    owned = directory / "visitor_stale.json"
    unrelated = directory / "other.json"
    owned.write_text("{}", encoding="utf-8")
    unrelated.write_text("{}", encoding="utf-8")
    old = time.time() - 100
    os.utime(owned, (old, old))
    os.utime(unrelated, (old, old))
    orchestrator.session_manager.cleanup_stale_temp_profiles(10)
    assert not owned.exists() and unrelated.exists()


def test_malformed_observation_rejected():
    manager = ProfileManager()
    profile = TemporaryVisitorProfile("abc")
    malformed = Observation(ObservationType.INTEREST, "", 1, 2.0, True, "bad", 0)
    _, accepted, report = manager.update(profile, [malformed])
    assert not accepted and report["rejected"] == 1


def test_import_initializes_no_hardware_modules():
    before = set(sys.modules)
    module = importlib.reload(sys.modules["seraj_dialogue"])
    added = set(sys.modules) - before
    forbidden = {"gpiozero", "RPi.GPIO", "pigpio", "picamera2", "sounddevice", "openai", "tkinter"}
    assert forbidden.isdisjoint(added)
    assert module.SerajDialogueOrchestrator


def test_clarification_target_is_none(orchestrator):
    s = start(orchestrator)
    result = orchestrator.process_turn(s.session_id, "شيء")
    assert result.target_file is None


def test_artifact_routes_to_artifacts(orchestrator):
    s = start(orchestrator)
    result = orchestrator.process_turn(s.session_id, "ما أصل ثوب الجلاية؟")
    assert result.target_file.name == "artifacts.md"


def test_museum_routes_to_museum(orchestrator):
    s = start(orchestrator)
    result = orchestrator.process_turn(s.session_id, "أين موقع المتحف؟")
    assert result.target_file.name == "museum.md"


@pytest.mark.parametrize("text", [
    "من أنت؟",
    "عرفيني عن نفسك",
    "ما اسمك؟",
    "ما وظيفتك؟",
])
def test_seraj_identity_routes_to_museum(orchestrator, text):
    s = start(orchestrator)
    result = orchestrator.process_turn(s.session_id, text)
    assert result.intent == Intent.SERAJ_IDENTITY
    assert result.target_file.name == "museum.md"
    assert result.identity_score > 0


def test_required_museum_sections_phrase(orchestrator):
    s = start(orchestrator)
    result = orchestrator.process_turn(s.session_id, "ما هي أقسام المتحف؟")
    assert result.intent == Intent.MUSEUM_GENERAL
    assert result.resolved_detail == "museum_sections"
    assert result.topic == "museum_sections"
    assert result.target_file.name == "museum.md"


def test_required_museum_location_phrase(orchestrator):
    s = start(orchestrator)
    result = orchestrator.process_turn(s.session_id, "أين المتحف؟")
    assert result.intent == Intent.MUSEUM_GENERAL
    assert result.target_file.name == "museum.md"


def test_required_bare_artifact_phrase_clarifies(orchestrator):
    s = start(orchestrator)
    result = orchestrator.process_turn(s.session_id, "ثوب الجلاية")
    assert result.intent == Intent.CLARIFICATION_REQUIRED
    assert result.topic_type == TopicType.ARTIFACT


def test_required_artifact_origin_phrase(orchestrator):
    s = start(orchestrator)
    result = orchestrator.process_turn(s.session_id, "من أين جاء ثوب الجلاية؟")
    assert result.intent == Intent.ARTIFACT
    assert result.target_file.name == "artifacts.md"


def test_strong_museum_overrides_previous_artifact(orchestrator):
    s = start(orchestrator)
    orchestrator.process_turn(s.session_id, "من أين جاء ثوب الجلاية؟")
    result = orchestrator.process_turn(s.session_id, "ما هي أقسام المتحف؟")
    assert result.intent == Intent.MUSEUM_GENERAL
    assert result.topic == "museum_sections"
    assert result.target_file.name == "museum.md"


def test_identity_overrides_pending_artifact_clarification(orchestrator):
    s = start(orchestrator)
    orchestrator.process_turn(s.session_id, "ثوب الجلاية")
    result = orchestrator.process_turn(s.session_id, "من أنت؟")
    assert result.intent == Intent.SERAJ_IDENTITY
    assert result.target_file.name == "museum.md"
    assert orchestrator.session_manager.get(s.session_id).pending_clarification is None


def test_required_unknown_vague_text_has_no_target(orchestrator):
    s = start(orchestrator)
    result = orchestrator.process_turn(s.session_id, "أخبرني")
    assert result.intent == Intent.CLARIFICATION_REQUIRED
    assert result.target_file is None


@pytest.mark.parametrize("text", ["مرحبا فقط", "طقس اليوم", "كلمات غير مرتبطة"])
def test_unrelated_text_never_defaults_to_artifacts(orchestrator, text):
    s = start(orchestrator)
    result = orchestrator.process_turn(s.session_id, text)
    assert result.intent == Intent.CLARIFICATION_REQUIRED
    assert result.target_file is None
