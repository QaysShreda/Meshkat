from __future__ import annotations

from .knowledge_registry import KnowledgeRegistry
from .models import PendingClarification, TopicType


class TopicExtractor:
    MUSEUM_TOPICS = (
        "المتحف", "القاعة", "القاعات", "الاقسام", "الحمامات", "التذاكر",
        "الجولات", "الحجز", "الخدمات", "المرافق", "التصوير",
    )

    def __init__(self, registry: KnowledgeRegistry):
        self.registry = registry

    def extract(
        self,
        text: str,
        previous_topic: str | None = None,
        previous_topic_type: TopicType = TopicType.UNKNOWN,
        pending: PendingClarification | None = None,
    ) -> tuple[str | None, TopicType, str]:
        artifact = self.registry.find_artifact(text)
        if artifact:
            return artifact.original_name, TopicType.ARTIFACT, "exact artifact name or alias"
        if any(signal in text for signal in self.MUSEUM_TOPICS):
            return "المتحف", TopicType.MUSEUM, "explicit museum topic"
        if pending and pending.topic:
            return pending.topic, pending.topic_type, "pending clarification context"
        contextual = (
            "هذه", "هذا", "اين", "أين", "اكثر", "أكثر", "عنها", "عنه",
            "صنعت", "اصل", "مادة", "قارن",
        )
        if previous_topic and any(signal in text for signal in contextual):
            return previous_topic, previous_topic_type, "reliable previous topic"
        return None, TopicType.UNKNOWN, "no reliable topic"
