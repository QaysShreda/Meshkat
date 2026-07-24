from __future__ import annotations

from .models import Observation, ObservationType


class ObservationExtractor:
    INTERESTS = {
        "history": ("التاريخ", "تاريخي", "قديما"),
        "archaeology": ("الاثار", "الآثار", "اثرية"),
        "architecture": ("العمارة", "المباني", "بنيت", "معمار"),
        "engineering": ("الهندسة", "كيف بنيت", "كيف تعمل"),
        "art": ("الفن", "الفنية", "لوحات"),
        "traditional_clothing": ("الاثواب", "الثوب", "الملابس التقليدية", "التطريز"),
        "craftsmanship": ("الحرف", "الصناعة", "كيف صنعت", "صناعة"),
        "materials": ("المواد", "المادة", "مصنوعة من"),
        "technology": ("التقنية", "التكنولوجيا"),
        "culture": ("الثقافة", "التراث"),
        "religion": ("الدين", "دينية"),
        "social_history": ("التاريخ الاجتماعي", "الحياة الاجتماعية"),
        "local_geography": ("الجغرافيا", "المنطقة", "القرية"),
        "museum_services": ("خدمات المتحف", "المرافق", "الحجز"),
    }
    EXPLANATION = {
        "concise": ("اختصر", "باختصار", "اجابة قصيرة"),
        "detailed": ("بالتفصيل", "تفصيلا", "اشرح اكثر"),
        "simplified": ("ببساطة", "بسيط", "سهل"),
        "technical": ("تقنيا", "تقني", "كيف صنعت", "كيف بنيت", "آلية"),
        "narrative": ("احك لي", "قصة"),
        "comparative": ("قارن", "مقارنة", "الفرق"),
        "chronological": ("زمنيا", "بالترتيب", "تسلسل"),
        "visual_description": ("صف شكل", "كيف تبدو"),
        "question_led": ("اسالني", "بالاسئلة"),
    }
    INTERACTION = {
        "prefers_direct_answer": ("اجب مباشرة", "مباشرة"),
        "prefers_guided_choices": ("اعطني خيارات", "خيارات"),
        "asks_follow_up_questions": ("اكثر", "ايضا", "سؤال اخر"),
        "enjoys_comparisons": ("قارن", "مقارنة"),
        "wants_recommendations": ("تنصحني", "اقترح"),
        "needs_clarification_support": ("لم افهم", "وضح", "ماذا تقصد"),
    }
    AUDIENCE = {
        "possible_child": ("انا طفل", "للطفل"),
        "possible_school_student": ("طالب مدرسة", "مشروع مدرسي"),
        "possible_university_student": ("طالب جامعة", "بحث جامعي"),
        "possible_educator": ("انا معلم", "انا معلمة"),
        "possible_researcher": ("انا باحث", "بحثي"),
        "possible_tourist": ("انا سائح", "اول زيارة"),
        "possible_specialist": ("انا متخصص", "انا خبيرة", "انا خبير"),
        "possible_school_group": ("مجموعة مدرسية", "طلاب المدرسة"),
    }

    def extract(self, text: str, turn: int, topic: str | None = None) -> list[Observation]:
        observations: list[Observation] = []
        explicit_interest = any(x in text for x in ("احب", "أحب", "اهتم", "مهتم"))
        self._extract_map(observations, text, turn, self.INTERESTS, ObservationType.INTEREST, explicit_interest)
        self._extract_map(observations, text, turn, self.EXPLANATION, ObservationType.EXPLANATION_PREFERENCE, True)
        self._extract_map(observations, text, turn, self.INTERACTION, ObservationType.INTERACTION_PREFERENCE, True)
        self._extract_map(observations, text, turn, self.AUDIENCE, ObservationType.AUDIENCE_HINT, True)
        if topic:
            observations.append(
                Observation(ObservationType.TOPIC_SIGNAL, topic, 1.0, 0.9, True, text, turn, "current_topic")
            )
        for key, signals in self.INTERESTS.items():
            if any(f"لا اريد {signal}" in text or f"لا أحب {signal}" in text for signal in signals):
                observations.append(
                    Observation(ObservationType.NEGATIVE_PREFERENCE, key, 0.0, 0.8, True, text, turn, "current_answer")
                )
        return observations

    @staticmethod
    def _extract_map(output, text, turn, mapping, kind, explicit):
        for key, signals in mapping.items():
            if any(signal in text for signal in signals):
                output.append(
                    Observation(
                        kind, key, 1.0, 0.9 if explicit else 0.62,
                        explicit, text, turn, "session",
                    )
                )

