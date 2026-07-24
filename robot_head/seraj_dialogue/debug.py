"""Centralized, opt-in diagnostics for dialogue and RAG routing."""

from __future__ import annotations

import inspect
import sys
from pathlib import Path
from typing import Any

from . import config
from .models import DialogueTurnResult, Intent


def _value(value: Any) -> Any:
    return getattr(value, "value", value)


def _boolean(value: Any) -> str:
    return "true" if bool(value) else "false"


def debug_print_dialogue_decision(result: DialogueTurnResult, session_state=None) -> None:
    if not config.SERAJ_DIALOGUE_DEBUG:
        return
    previous_intent = result.previous_intent
    previous_topic = result.previous_topic
    pending = result.had_pending_clarification
    if session_state is not None:
        previous_intent = previous_intent or session_state.previous_intent
        previous_topic = previous_topic or session_state.current_topic
        pending = pending or bool(session_state.pending_clarification)
    will_call_rag = (
        result.intent in {
            Intent.SERAJ_IDENTITY, Intent.ARTIFACT, Intent.MUSEUM_GENERAL,
        }
        and result.target_file is not None
        and not result.clarification_needed
        and not result.session_should_end
    )
    print("=" * 60)
    source_id = (
        "museum" if result.target_file and Path(result.target_file).name == "museum.md"
        else "artifacts" if result.target_file and Path(result.target_file).name == "artifacts.md"
        else "none"
    )
    print("[SERAJ TURN ROUTING DEBUG]")
    print(f"session_id: {result.session_id}")
    print(f"turn_number: {result.turn_number}\n")
    print("original_text:")
    print(result.original_text)
    print("\nnormalized_text:")
    print(result.normalized_text)
    print(f"\nprevious_turn_intent:\n{_value(previous_intent)}")
    print(f"\ncurrent_turn_intent:\n{_value(result.intent)}")
    print(f"\nintent_confidence:\n{result.intent_confidence:.2f}")
    print(f"\nprevious_topic:\n{previous_topic}")
    print(f"\ncurrent_topic:\n{result.topic}")
    print(f"\npending_clarification_before_turn:\n{_boolean(pending)}")
    print(
        "\npending_clarification_overridden:\n"
        f"{_boolean(result.pending_clarification_overridden)}"
    )
    print(f"\nidentity_score:\n{result.identity_score:.2f}")
    print(f"\nmuseum_score:\n{result.museum_score:.2f}")
    print(f"\nartifact_score:\n{result.artifact_score:.2f}")
    print(f"\nmatched_identity_signals:\n{result.matched_identity_signals}")
    print(f"\nmatched_museum_signals:\n{result.matched_museum_signals}")
    print(f"\nmatched_artifact_signals:\n{result.matched_artifact_signals}")
    print(f"\ntopic_type:\n{_value(result.topic_type)}")
    print(f"\nresolved_detail:\n{result.resolved_detail}")
    print(f"\nclarification_needed:\n{_boolean(result.clarification_needed)}")
    print(f"\nclarification_question:\n{result.clarification_question}")
    target = str(Path(result.target_file).resolve()) if result.target_file else None
    print(f"\nselected_source_id:\n{source_id}")
    print(f"\nrequested_target_file:\n{target}")
    print(f"\nrouting_reason:\n{result.routing_reason or result.stage_transition_reason}")
    print(f"\ncurrent_dialogue_stage:\n{_value(result.current_stage)}")
    print(f"\nprofile_summary:\n{result.profile_summary}")
    print(f"\nwill_call_rag:\n{_boolean(will_call_rag)}")
    print("=" * 60)


def debug_print_rag_routing(
    intent: Intent | str,
    requested_source: Path,
    actual_source: Path,
    cache_file: Path | None,
) -> None:
    if not config.SERAJ_DIALOGUE_DEBUG:
        return
    print("[RAG ROUTING]")
    print(f"intent: {_value(intent)}")
    print(f"requested_source: {Path(requested_source).resolve()}")
    print(f"actual_source_used: {Path(actual_source).resolve()}")
    print(f"cache_file_used: {Path(cache_file).resolve() if cache_file else None}")


def debug_print_rag_source(
    requested_source: Path,
    actual_source: Path,
    cache_source: str,
    cache_hash_matches_source: bool,
    retrieved_chunks: list[dict[str, Any]],
) -> None:
    if not config.SERAJ_DIALOGUE_DEBUG:
        return
    print("[RAG SOURCE DEBUG]")
    print(f"requested_source: {Path(requested_source).resolve()}")
    print(f"actual_source_loaded: {Path(actual_source).resolve()}")
    print(f"cache_source: {cache_source}")
    print(f"cache_hash_matches_source: {_boolean(cache_hash_matches_source)}")
    print(f"retrieved_chunk_count: {len(retrieved_chunks)}")
    print(
        "retrieved_chunk_sources: "
        f"{[item['source'] for item in retrieved_chunks]}"
    )
    print(
        "top_retrieval_scores: "
        f"{[round(float(item['score']), 4) for item in retrieved_chunks]}"
    )


def debug_print_retrieved_context(retrieved_chunks: list[dict[str, Any]]) -> None:
    if not config.SERAJ_DIALOGUE_DEBUG:
        return
    print("[RETRIEVED CONTEXT]")
    for number, item in enumerate(retrieved_chunks, start=1):
        preview = " ".join(str(item["text"]).split())[:160]
        print(f"chunk_{number}_source: {item['source']}")
        print(f"chunk_{number}_heading: {item['heading']}")
        print(f"chunk_{number}_score: {float(item['score']):.4f}")
        print(f"chunk_{number}_preview: {preview}")


def debug_print_runtime_sources(orchestrator) -> None:
    if not config.SERAJ_DIALOGUE_DEBUG:
        return
    classifier = orchestrator.intent_classifier
    classifier_type = type(classifier)
    orchestrator_type = type(orchestrator)
    print("[INTENT CLASSIFIER SOURCE]")
    print(f"module: {classifier_type.__module__}")
    print(f"class: {classifier_type.__name__}")
    print(f"file: {Path(inspect.getfile(classifier_type)).resolve()}")
    print("[DIALOGUE ORCHESTRATOR SOURCE]")
    print(f"module: {orchestrator_type.__module__}")
    print(f"class: {orchestrator_type.__name__}")
    print(f"file: {Path(inspect.getfile(orchestrator_type)).resolve()}")
    print("[MUSEUM KNOWLEDGE INDEX]")
    for key, metadata in orchestrator.registry.museum_section_index.items():
        print(
            f"{key}: available={_boolean(metadata['available'])}; "
            f"headings={metadata['headings']}"
        )

    implementations = {
        candidate
        for module in tuple(sys.modules.values())
        if module is not None
        for candidate in (getattr(module, "IntentClassifier", None),)
        if inspect.isclass(candidate)
    }
    if len(implementations) > 1:
        print("[INTENT CLASSIFIER CONFLICT]")
        for candidate in implementations:
            print(
                f"{candidate.__module__}.{candidate.__name__}: "
                f"{Path(inspect.getfile(candidate)).resolve()}"
            )
