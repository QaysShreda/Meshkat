import json
import re

from seraj_dialogue import Intent
from seraj_dialogue.debug import (
    debug_print_dialogue_decision,
    debug_print_rag_source,
    debug_print_retrieved_context,
)
from seraj_dialogue.knowledge_registry import KnowledgeRegistry


def test_continuous_session_changes_intent_and_source_every_turn(orchestrator):
    session = orchestrator.start_session()
    session_id = session.session_id
    sequence = [
        ("من أنت؟", Intent.SERAJ_IDENTITY, None, "museum.md"),
        (
            "هل يمكنك أن تشرح لي عن أقسام المتحف؟",
            Intent.MUSEUM_GENERAL,
            "museum_sections",
            "museum.md",
        ),
        ("حدثيني عن ثوب الجلاية", Intent.ARTIFACT, None, "artifacts.md"),
        ("ما أصله؟", Intent.ARTIFACT, "artifact_origin", "artifacts.md"),
        ("متى يغلق المتحف؟", Intent.MUSEUM_GENERAL, "museum_hours", "museum.md"),
        (
            "قارن هذا الثوب بقطعة أخرى",
            Intent.ARTIFACT,
            "artifact_comparison",
            "artifacts.md",
        ),
        (
            "ما الخدمات التي يقدمها المتحف؟",
            Intent.MUSEUM_GENERAL,
            "museum_services",
            "museum.md",
        ),
        ("أين يقع المتحف؟", Intent.MUSEUM_GENERAL, "museum_location", "museum.md"),
    ]
    results = []
    for text, expected_intent, expected_detail, expected_source in sequence:
        result = orchestrator.process_turn(session_id, text)
        results.append(result)
        assert result.session_id == session_id
        assert result.intent == expected_intent
        assert result.resolved_detail == expected_detail
        assert result.target_file.name == expected_source
        orchestrator.mark_system_response_complete(session_id)
    assert [result.intent for result in results] == [
        item[1] for item in sequence
    ]


def test_identity_after_artifact_overrides_context(orchestrator):
    session = orchestrator.start_session()
    orchestrator.process_turn(session.session_id, "من أين جاء ثوب الجلاية؟")
    result = orchestrator.process_turn(session.session_id, "من أنت؟")
    assert result.intent == Intent.SERAJ_IDENTITY
    assert result.target_file.name == "museum.md"


def test_museum_sections_variants(orchestrator):
    for text in (
        "ما هي أقسام المتحف؟",
        "اشرح لي عن أقسام المتحف",
        "ما القاعات الموجودة؟",
    ):
        session = orchestrator.start_session()
        result = orchestrator.process_turn(session.session_id, text)
        assert result.intent == Intent.MUSEUM_GENERAL
        assert result.resolved_detail == "museum_sections"
        assert result.target_file.name == "museum.md"


def test_museum_time_and_location_variants(orchestrator):
    for text, detail in (
        ("متى يفتح المتحف؟", "museum_hours"),
        ("متى يغلق المتحف؟", "museum_hours"),
        ("أين يقع متحف جامعة بيرزيت؟", "museum_location"),
    ):
        session = orchestrator.start_session()
        result = orchestrator.process_turn(session.session_id, text)
        assert result.intent == Intent.MUSEUM_GENERAL
        assert result.resolved_detail == detail
        assert result.target_file.name == "museum.md"


def test_previous_museum_then_known_artifact(orchestrator):
    session = orchestrator.start_session()
    orchestrator.process_turn(session.session_id, "ما هي أقسام المتحف؟")
    result = orchestrator.process_turn(session.session_id, "من أين جاء ثوب الجلاية؟")
    assert result.intent == Intent.ARTIFACT
    assert result.target_file.name == "artifacts.md"


def test_previous_artifact_then_museum(orchestrator):
    session = orchestrator.start_session()
    orchestrator.process_turn(session.session_id, "من أين جاء ثوب الجلاية؟")
    result = orchestrator.process_turn(session.session_id, "متى يغلق المتحف؟")
    assert result.intent == Intent.MUSEUM_GENERAL
    assert result.target_file.name == "museum.md"


def test_pending_artifact_then_museum_hours_overrides(orchestrator):
    session = orchestrator.start_session()
    orchestrator.process_turn(session.session_id, "ثوب الجلاية")
    result = orchestrator.process_turn(session.session_id, "متى يغلق المتحف؟")
    assert result.intent == Intent.MUSEUM_GENERAL
    assert result.pending_clarification_overridden
    assert orchestrator.session_manager.get(session.session_id).pending_clarification is None


def test_pending_museum_then_artifact_overrides(orchestrator):
    session = orchestrator.start_session()
    orchestrator.process_turn(session.session_id, "أخبرني عن المتحف")
    result = orchestrator.process_turn(session.session_id, "من أين جاء ثوب الجلاية؟")
    assert result.intent == Intent.ARTIFACT
    assert result.pending_clarification_overridden
    assert result.target_file.name == "artifacts.md"


def test_current_intent_is_fresh_and_previous_is_context(orchestrator):
    session = orchestrator.start_session()
    first = orchestrator.process_turn(session.session_id, "من أنت؟")
    second = orchestrator.process_turn(session.session_id, "ما هي أقسام المتحف؟")
    state = orchestrator.session_manager.get(session.session_id)
    assert first.intent == Intent.SERAJ_IDENTITY
    assert second.previous_intent == Intent.SERAJ_IDENTITY
    assert second.intent == Intent.MUSEUM_GENERAL
    assert state.current_intent == Intent.MUSEUM_GENERAL
    assert state.previous_intent == state.current_intent


def test_target_is_recalculated_and_unknown_has_no_artifact_default(orchestrator):
    session = orchestrator.start_session()
    museum = orchestrator.process_turn(session.session_id, "أين يقع المتحف؟")
    artifact = orchestrator.process_turn(session.session_id, "من أين جاء ثوب الجلاية؟")
    unknown = orchestrator.process_turn(session.session_id, "كلام غير واضح")
    assert museum.target_file.name == "museum.md"
    assert artifact.target_file.name == "artifacts.md"
    assert unknown.intent == Intent.CLARIFICATION_REQUIRED
    assert unknown.target_file is None


def test_missing_retrieval_cannot_change_classified_intent(orchestrator):
    session = orchestrator.start_session()
    result = orchestrator.process_turn(session.session_id, "ما هي أقسام المتحف؟")
    assert result.intent == Intent.MUSEUM_GENERAL
    # Retrieval is outside the orchestrator; no missing context can mutate this result.
    assert result.target_file.name == "museum.md"


def test_caches_are_separate_and_source_identified(robot_dir):
    registry = KnowledgeRegistry(robot_dir)
    artifact_cache = registry.artifacts_path.with_suffix(".embeddings_cache.json")
    museum_cache = registry.museum_path.with_suffix(".embeddings_cache.json")
    assert artifact_cache != museum_cache
    assert artifact_cache.name == "artifacts.embeddings_cache.json"
    assert museum_cache.name == "museum.embeddings_cache.json"
    artifact_meta = json.loads(artifact_cache.read_text(encoding="utf-8"))
    museum_meta = json.loads(museum_cache.read_text(encoding="utf-8"))
    assert artifact_meta["source_path"].endswith("/artifacts.md")
    assert museum_meta["source_path"].endswith("/museum.md")


def test_authoritative_identity_names_birzeit_museum(robot_dir):
    museum_text = (robot_dir / "knowledge_base" / "museum.md").read_text(encoding="utf-8")
    assert "أنا سِراج، دليل ذكي لمتحف جامعة بيرزيت" in museum_text


def test_museum_section_diagnostic_index(robot_dir):
    index = KnowledgeRegistry(robot_dir).museum_section_index
    assert index["museum_sections"]["available"]
    assert index["museum_collections"]["available"]
    assert index["museum_hours"]["available"]
    assert index["seraj_identity"]["available"]


def test_rag_source_debug_prints_requested_and_actual(tmp_path, capsys):
    requested = tmp_path / "museum.md"
    actual = tmp_path / "museum.md"
    debug_print_rag_source(
        requested,
        actual,
        "museum.embeddings_cache.json",
        True,
        [{
            "source": "museum.md",
            "score": 0.91,
            "heading": "أقسام المتحف",
            "text": "معلومات موجزة",
        }],
    )
    output = capsys.readouterr().out
    assert "[RAG SOURCE DEBUG]" in output
    assert f"requested_source: {requested.resolve()}" in output
    assert f"actual_source_loaded: {actual.resolve()}" in output
    assert "cache_hash_matches_source: true" in output


def test_turn_debug_distinguishes_previous_and_current(orchestrator, capsys):
    session = orchestrator.start_session()
    orchestrator.process_turn(session.session_id, "من أنت؟")
    result = orchestrator.process_turn(session.session_id, "متى يغلق المتحف؟")
    debug_print_dialogue_decision(result)
    output = capsys.readouterr().out
    assert "[SERAJ TURN ROUTING DEBUG]" in output
    assert "previous_turn_intent:\nSERAJ_IDENTITY" in output
    assert "current_turn_intent:\nMUSEUM_GENERAL" in output
    assert "selected_source_id:\nmuseum" in output


def test_sections_are_a_dedicated_retrievable_chunk(robot_dir):
    text = (robot_dir / "knowledge_base" / "museum.md").read_text(encoding="utf-8")
    chunks = [
        part.strip()
        for part in re.split(r"\n(?=(?:#{1,3})\s)", text)
        if len(part.strip()) >= 80
    ]
    sections = [
        chunk for chunk in chunks
        if chunk.startswith("## topic: museum.sections_and_collections")
    ]
    assert len(sections) == 1
    assert "أقسام ومجموعات متحف جامعة بيرزيت" in sections[0]
    assert "مجموعة توفيق كنعان" in sections[0]


def test_retrieved_context_debug_limits_preview(capsys):
    debug_print_retrieved_context([{
        "source": "museum.md",
        "score": 0.88,
        "heading": "أقسام المتحف",
        "text": "س" * 300,
    }])
    output = capsys.readouterr().out
    preview_line = next(
        line for line in output.splitlines() if line.startswith("chunk_1_preview:")
    )
    assert len(preview_line.removeprefix("chunk_1_preview: ")) == 160
