from dataclasses import dataclass


@dataclass(frozen=True)
class EndingDecision:
    kind: str
    should_end: bool
    clarification_question: str | None = None


class SessionEndingDetector:
    STRONG = (
        "هذا كل شيء", "هذا كل شي", "انتهيت", "انتهت اسئلتي", "مع السلامة",
        "الي اللقاء", "وداعا", "لا اريد شيئا اخر",
    )
    AMBIGUOUS = ("شكرا", "تمام شكرا", "يعطيك العافية", "خلص", "تمام", "اوكي", "يكفي", "بس هيك")
    CONTINUATION = ("لكن", "سؤال اخر", "واين", "وكيف", "وماذا", "ايضا", "أين", "كيف")

    def detect(self, text: str) -> EndingDecision:
        if any(phrase in text for phrase in self.STRONG):
            return EndingDecision("strong", True)
        if any(phrase in text for phrase in self.AMBIGUOUS):
            if any(marker in text for marker in self.CONTINUATION):
                return EndingDecision("continuation", False)
            return EndingDecision(
                "ambiguous", False,
                "هل انتهت جولتك، أم ترغب في معرفة شيء آخر؟",
            )
        return EndingDecision("none", False)

