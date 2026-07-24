"""Hardware-free routing diagnostic. No OpenAI, audio, GUI, or GPIO imports."""

from .debug import debug_print_dialogue_decision, debug_print_runtime_sources
from .orchestrator import SerajDialogueOrchestrator


def main() -> None:
    orchestrator = SerajDialogueOrchestrator()
    debug_print_runtime_sources(orchestrator)
    session = orchestrator.start_session()
    for text in (
        "من أنت؟",
        "ما هي أقسام المتحف؟",
        "ثوب الجلاية",
        "الأصل",
        "ما أوقات زيارة المتحف؟",
    ):
        result = orchestrator.process_turn(session.session_id, text)
        debug_print_dialogue_decision(result)
        if not result.session_should_end:
            orchestrator.mark_system_response_complete(session.session_id)
    orchestrator.end_session(session.session_id, "demo_complete")


if __name__ == "__main__":
    main()

