from __future__ import annotations

from .models import TopicType


class RequestedDetailDetector:
    ARTIFACT_DETAILS = {
        "artifact_origin": (
            "الاصل", "اصل", "اصله", "اصلها", "المنطقة", "من اين", "جاءت من",
        ),
        "artifact_period": ("الفترة", "العصر", "التاريخ", "متي"),
        "artifact_use": ("الاستخدام", "تستخدم", "استعمل", "وظيفتها", "لماذا"),
        "artifact_material": ("المادة", "مصنوعة من", "مما صنعت", "الخامة"),
        "artifact_manufacture": ("الصناعة", "طريقة صناعتها", "كيف صنعت", "صنعت"),
        "artifact_decoration": ("الزخرفة", "الزخارف", "النقوش", "التطريز"),
        "artifact_cultural_significance": ("الدلالة", "الاهمية", "المعني الثقافي"),
        "artifact_comparison": ("قارن", "مقارنة", "الفرق", "تشبه"),
        "artifact_display_location": ("مكان عرض", "اين تعرض", "اي قاعة"),
        "artifact_identity": ("ما هذه", "ما هو", "ما هي", "عرفني"),
    }
    MUSEUM_DETAILS = {
        "museum_location": (
            "موقع المتحف", "اين المتحف", "اين يقع", "يقع المتحف", "العنوان", "الموقع",
        ),
        "museum_hours": (
            "اوقات الزيارة", "اوقات زيارة", "ساعات الزيارة", "ساعات زيارة",
            "مواعيد", "متي يفتح", "متى يفتح", "متي يغلق", "متى يغلق",
            "وقت الاغلاق", "وقت الإغلاق", "وقت الفتح",
        ),
        "museum_sections": ("الاقسام", "اقسام", "القاعات", "قاعات", "القاعة الرئيسية"),
        "museum_services": ("الخدمات", "خدمة", "الخدمات التي يقدمها"),
        "museum_photography": ("التصوير", "اصور", "الكاميرا"),
        "museum_booking": ("الحجز", "احجز", "التذاكر"),
        "museum_tours": ("الجولات", "جولة", "مرشد"),
        "museum_access": ("الوصول", "ذوي الاعاقة", "كرسي متحرك"),
        "museum_history": ("تاريخ المتحف", "تاسس", "نشاة المتحف"),
        "museum_facilities": ("المرافق", "الحمامات", "مقهي", "مصعد"),
    }

    def detect(self, text: str, topic_type: TopicType | None = None) -> str | None:
        groups = []
        if topic_type != TopicType.MUSEUM:
            groups.append(self.ARTIFACT_DETAILS)
        if topic_type != TopicType.ARTIFACT:
            groups.append(self.MUSEUM_DETAILS)
        for mapping in groups:
            for detail, signals in mapping.items():
                if any(signal in text for signal in signals):
                    return detail
        return None
