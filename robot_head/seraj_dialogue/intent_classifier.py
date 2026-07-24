from __future__ import annotations

from . import config
from .detail_detector import RequestedDetailDetector
from .knowledge_registry import KnowledgeRegistry
from .models import ClassificationResult, Intent, PendingClarification, TopicType


class IntentClassifier:
    IDENTITY_SIGNALS = (
        "من انت", "مين انت", "من انتي", "مين انتي", "عرفي عن نفسك",
        "عرفيني عن نفسك", "ما اسمك", "شو اسمك", "ماذا تفعلين",
        "ماذا تستطيعين ان تفعلي", "ما وظيفتك", "شو وظيفتك",
        "كيف تساعدين الزوار", "لماذا اسمك سراج", "ما معني اسم سراج",
        "هل انت روبوت", "انت روبوت", "من صنعك", "من قام بتطويرك",
    )
    ARTIFACT_SIGNALS = (
        "قطعة", "اثرية", "أثرية", "ثوب", "اداة", "أداة", "مادة", "زخرفة",
        "صناعة", "استخدام", "الفترة", "الاصل", "المنطقة", "قارن",
    )
    MUSEUM_SIGNALS = (
        "المتحف", "متحف جامعة بيرزيت", "جامعة بيرزيت", "الموقع",
        "اوقات الزيارة", "اوقات زيارة", "ساعات الزيارة", "ساعات زيارة",
        "وقت الفتح", "وقت الاغلاق", "متي يفتح", "متى يفتح", "متي يغلق",
        "متى يغلق", "القسم", "الاقسام", "القاعات", "قاعات المتحف",
        "محتويات المتحف", "مجموعات المتحف", "معروضات المتحف", "الخدمات",
        "التصوير", "الحجز", "الجولات", "التذاكر", "المرافق", "الوصول",
        "الدخول", "الزيارة", "الحمامات", "القاعة الرئيسية",
    )
    STRONG_MUSEUM_PHRASES = (
        "اقسام المتحف", "القاعات", "ما القاعات الموجودة", "ماذا يوجد في المتحف",
        "ما الذي يعرضه المتحف", "اين المتحف", "موقع المتحف", "اوقات الزيارة",
        "اوقات زيارة", "متحف جامعة بيرزيت", "جامعة بيرزيت", "محتويات المتحف",
        "مجموعات المتحف", "معروضات المتحف", "متي يفتح المتحف",
        "متى يفتح المتحف", "متي يغلق المتحف", "متى يغلق المتحف",
        "الخدمات المتوفرة", "التصوير مسموح", "اين الحمامات", "توجد جولات",
        "كيف احجز زيارة",
    )

    def __init__(self, registry: KnowledgeRegistry, detail_detector: RequestedDetailDetector):
        self.registry = registry
        self.detail_detector = detail_detector

    def classify(
        self,
        text: str,
        previous_intent: Intent | None = None,
        previous_topic: str | None = None,
        pending_clarification: PendingClarification | None = None,
        topic_type: TopicType = TopicType.UNKNOWN,
    ) -> ClassificationResult:
        artifact_score = 0.0
        museum_score = 0.0
        identity_score = 0.0
        artifact_matches: list[str] = []
        museum_matches: list[str] = []
        identity_matches: list[str] = []
        artifact = self.registry.find_artifact(text)
        if artifact:
            artifact_score += config.ARTIFACT_NAME_WEIGHT
            artifact_matches.append(f"artifact:{artifact.original_name}")
        for signal in self.IDENTITY_SIGNALS:
            if signal in text:
                identity_score += config.IDENTITY_SIGNAL_WEIGHT
                identity_matches.append(signal)
        for signal in self.ARTIFACT_SIGNALS:
            if signal in text:
                artifact_score += config.ARTIFACT_SIGNAL_WEIGHT
                artifact_matches.append(signal)
        for signal in self.MUSEUM_SIGNALS:
            if signal in text:
                museum_score += config.MUSEUM_SIGNAL_WEIGHT
                museum_matches.append(signal)
        strong_museum_matches = [
            signal for signal in self.STRONG_MUSEUM_PHRASES if signal in text
        ]
        for signal in strong_museum_matches:
            if signal not in museum_matches:
                museum_score += config.MUSEUM_SIGNAL_WEIGHT
                museum_matches.append(signal)

        # Detect each domain independently. A generic phrase such as "ما هي"
        # must not hide a stronger museum detail such as "أقسام المتحف".
        artifact_detail = self.detail_detector.detect(text, TopicType.ARTIFACT)
        museum_detail = self.detail_detector.detect(text, TopicType.MUSEUM)
        if artifact_detail:
            artifact_score += config.ARTIFACT_DETAIL_WEIGHT
            artifact_matches.append(f"detail:{artifact_detail}")
        if museum_detail:
            museum_score += config.ARTIFACT_DETAIL_WEIGHT
            museum_matches.append(f"detail:{museum_detail}")

        if previous_topic and topic_type == TopicType.ARTIFACT and self._is_contextual(text):
            artifact_score += config.CONTEXT_WEIGHT
            artifact_matches.append("artifact_context")
        if previous_topic and topic_type == TopicType.MUSEUM and self._is_contextual(text):
            museum_score += config.CONTEXT_WEIGHT
            museum_matches.append("museum_context")

        high = max(identity_score, artifact_score, museum_score)
        gap = abs(artifact_score - museum_score)
        confidence = min(1.0, high / 7.0) if high else 0.0
        if identity_matches:
            intent = Intent.SERAJ_IDENTITY
            confidence = min(1.0, identity_score / config.IDENTITY_SIGNAL_WEIGHT)
            reason = "strong explicit Seraj identity or capability request"
        elif strong_museum_matches:
            intent = Intent.MUSEUM_GENERAL
            reason = "strong explicit museum-general request overrides prior context"
        elif max(artifact_score, museum_score) < config.MIN_INTENT_SCORE:
            intent = Intent.CLARIFICATION_REQUIRED
            reason = "intent score below configured minimum"
        elif gap < config.AMBIGUITY_MARGIN and artifact_score and museum_score:
            intent = Intent.CLARIFICATION_REQUIRED
            reason = "artifact and museum scores are too close"
        elif artifact_score > museum_score:
            intent = Intent.ARTIFACT
            reason = "artifact signals dominate"
        else:
            intent = Intent.MUSEUM_GENERAL
            reason = "museum signals dominate"

        detail = (
            artifact_detail if intent == Intent.ARTIFACT
            else museum_detail if intent == Intent.MUSEUM_GENERAL
            else None
        )

        # A bare artifact or generic museum request needs an interactive detail choice.
        if intent == Intent.ARTIFACT and artifact and detail is None and self._bare_request(text, artifact.normalized_name, artifact.normalized_aliases):
            intent = Intent.CLARIFICATION_REQUIRED
            reason = "artifact identified without requested detail"
        if intent == Intent.MUSEUM_GENERAL and detail is None and self._generic_museum_request(text):
            intent = Intent.CLARIFICATION_REQUIRED
            reason = "general museum request needs a detail choice"

        return ClassificationResult(
            intent=intent,
            confidence=confidence,
            artifact_score=artifact_score,
            museum_score=museum_score,
            identity_score=identity_score,
            matched_signals=artifact_matches + museum_matches + identity_matches,
            matched_artifact_signals=artifact_matches,
            matched_museum_signals=museum_matches,
            matched_identity_signals=identity_matches,
            reason=reason,
            target_file=self.registry.target_for(intent),
            resolved_detail=detail,
            matched_artifact=artifact.original_name if artifact else None,
        )

    @staticmethod
    def _is_contextual(text: str) -> bool:
        return any(
            x in text
            for x in (
                "اكثر", "أكثر", "عنها", "عنه", "هذه", "هذا", "صنعت",
                "اين", "أين", "اصل", "مادة", "قارن",
            )
        )

    @staticmethod
    def _bare_request(text: str, name: str, aliases: tuple[str, ...]) -> bool:
        fillers = ("اخبرني عن", "حدثني عن", "معلومات عن", "ما هي", "ما هو")
        stripped = text
        for filler in fillers:
            stripped = stripped.replace(filler, "")
        return stripped.strip() in {name, *aliases}

    @staticmethod
    def _generic_museum_request(text: str) -> bool:
        return text.strip() in {
            "المتحف", "اخبرني عن المتحف", "حدثني عن المتحف", "معلومات عن المتحف"
        }
