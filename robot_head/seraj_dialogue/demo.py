from .orchestrator import SerajDialogueOrchestrator


def main() -> None:
    orchestrator = SerajDialogueOrchestrator()
    session = orchestrator.start_session()
    turns = [
        "مرحبا، أنا أحب التاريخ والهندسة",
        "أحب معرفة كيف بنيت الأشياء القديمة",
        "ثوب الجلاية",
        "طريقة صناعته",
        "شكرا لكن أين القاعة الرئيسية؟",
        "هذا كل شيء",
    ]
    for text in turns:
        result = orchestrator.process_turn(session.session_id, text)
        print(f"\nVisitor: {text}")
        print(
            f"intent={result.intent.value} stage={result.current_stage.value} "
            f"detail={result.resolved_detail} target={result.target_file}"
        )
        print(f"profile={result.profile_summary}")
        if result.clarification_question:
            print(f"Seraj: {result.clarification_question}")
        if result.farewell_message:
            print(f"Seraj: {result.farewell_message}")


if __name__ == "__main__":
    main()

