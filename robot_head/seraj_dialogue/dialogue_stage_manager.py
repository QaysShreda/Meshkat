from .models import DialogueStage, Intent


class DialogueStageManager:
    def transition(
        self,
        current: DialogueStage,
        intent: Intent,
        text: str,
        resolved_clarification: bool = False,
    ) -> tuple[DialogueStage, str]:
        if intent == Intent.CLARIFICATION_REQUIRED:
            return DialogueStage.CLARIFICATION, "clarification required"
        if any(x in text for x in ("تنصحني", "اقترح", "ماذا اري")):
            return DialogueStage.RECOMMENDATION, "visitor requested recommendation"
        if any(x in text for x in ("الحمامات", "القاعة", "المرافق", "التذاكر", "الحجز")):
            return DialogueStage.RECEPTION_SUPPORT, "visitor requested reception support"
        if any(x in text for x in ("قارن", "مقارنة", "الفرق")):
            return DialogueStage.COMPARISON, "visitor requested comparison"
        if any(x in text for x in ("اكثر", "أكثر", "بالتفصيل")):
            return DialogueStage.DEEPENING, "visitor requested deeper explanation"
        if resolved_clarification:
            return DialogueStage.INFORMATION_REQUEST, "clarification resolved"
        if current == DialogueStage.SESSION_OPENING and intent == Intent.CLARIFICATION_REQUIRED:
            return DialogueStage.DISCOVERY, "session discovery"
        return DialogueStage.INFORMATION_REQUEST, "clear information request"

