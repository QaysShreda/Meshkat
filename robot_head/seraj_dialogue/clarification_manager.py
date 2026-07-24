from __future__ import annotations

from .arabic_normalizer import normalize_arabic
from .models import ClarificationOption, PendingClarification, TopicType


class ClarificationManager:
    def create(
        self, topic: str | None, topic_type: TopicType, text: str, turn: int
    ) -> PendingClarification:
        if topic_type == TopicType.ARTIFACT and topic:
            if text.strip() in {"اين", "أين"}:
                options = [
                    self._option("artifact_origin", "المنطقة التي جاءت منها", "الاصل", "المنطقة", "من اين"),
                    self._option("artifact_display_location", "مكان عرضها داخل المتحف", "مكان العرض", "القاعة"),
                ]
                question = f"هل تسأل عن المنطقة التي جاء منها {topic}، أم عن مكان عرضه داخل المتحف؟"
            elif "اكثر" in text or "أكثر" in text:
                options = [
                    self._option("artifact_period", "تاريخه", "التاريخ", "الفترة"),
                    self._option("artifact_manufacture", "طريقة صناعته", "الصناعة", "كيف صنعت"),
                    self._option("artifact_decoration", "زخارفه", "الزخارف", "التطريز"),
                ]
                question = f"هل تريد التوسع في تاريخه، طريقة صناعته، أم زخارفه؟"
            else:
                options = [
                    self._option("artifact_origin", "أصله ومنطقته", "الاصل", "المنطقة", "من اين"),
                    self._option("artifact_use", "استخدامه", "الاستخدام", "وظيفته"),
                    self._option("artifact_manufacture", "طريقة صناعته", "الصناعة", "كيف صنع"),
                    self._option("artifact_decoration", "زخارفه", "الزخرفة", "التطريز"),
                ]
                question = f"هل تريد معرفة أصل {topic}، استخدامه، طريقة صناعته، أم زخارفه؟"
            kind = "artifact_detail"
        elif topic_type == TopicType.MUSEUM:
            options = [
                self._option("museum_location", "موقع المتحف", "الموقع", "اين"),
                self._option("museum_hours", "أوقات الزيارة", "الاوقات", "الساعات"),
                self._option("museum_sections", "الأقسام والقاعات", "الاقسام", "القاعات"),
                self._option("museum_services", "الخدمات", "الخدمات", "المرافق"),
            ]
            question = "هل تريد معرفة موقع المتحف، أوقات الزيارة، الأقسام، أم الخدمات؟"
            kind = "museum_detail"
        else:
            options = [
                self._option("artifact", "معلومات عن قطعة أثرية", "قطعة", "اثرية", "ثوب", "اداة"),
                self._option("museum", "معلومات عامة عن المتحف", "المتحف", "زيارة", "قاعة"),
            ]
            question = "هل تريد معلومات عن قطعة أثرية، أم معلومات عامة عن المتحف؟"
            kind = "intent"
        return PendingClarification(True, topic, topic_type, kind, question, options, turn)

    def resolve(self, pending: PendingClarification, text: str) -> ClarificationOption | None:
        normalized = normalize_arabic(text)
        matches = []
        for option in pending.options:
            aliases = {normalize_arabic(option.label), *(normalize_arabic(a) for a in option.aliases)}
            if normalized in aliases or any(len(a) >= 4 and a in normalized for a in aliases):
                matches.append(option)
        return matches[0] if len(matches) == 1 else None

    @staticmethod
    def _option(option_id: str, label: str, *aliases: str) -> ClarificationOption:
        return ClarificationOption(option_id, label, list(aliases))

