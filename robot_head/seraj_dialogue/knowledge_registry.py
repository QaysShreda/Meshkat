from __future__ import annotations

import re
from pathlib import Path

from .arabic_normalizer import normalize_arabic
from .models import ArtifactRecord, Intent


class KnowledgeRegistry:
    """Canonical knowledge paths and a conservative in-memory artifact index."""

    def __init__(self, robot_head_dir: Path | None = None):
        self.robot_head_dir = (
            Path(robot_head_dir).resolve()
            if robot_head_dir
            else Path(__file__).resolve().parent.parent
        )
        self.knowledge_dir = self.robot_head_dir / "knowledge_base"
        self.artifacts_path = (self.knowledge_dir / "artifacts.md").resolve()
        self.museum_path = (self.knowledge_dir / "museum.md").resolve()
        self._validate()
        self.artifact_index = tuple(self._build_artifact_index())
        self.museum_section_index = self._build_museum_section_index()

    def _validate(self) -> None:
        for path in (self.artifacts_path, self.museum_path):
            if not path.is_file():
                raise FileNotFoundError(f"Required Seraj knowledge file missing: {path}")

    def target_for(self, intent: Intent) -> Path | None:
        if intent == Intent.ARTIFACT:
            return self.artifacts_path
        if intent in (Intent.MUSEUM_GENERAL, Intent.SERAJ_IDENTITY):
            return self.museum_path
        return None

    def _build_artifact_index(self) -> list[ArtifactRecord]:
        text = self.artifacts_path.read_text(encoding="utf-8")
        records: list[ArtifactRecord] = []
        sections = re.split(r"(?m)^# ARTIFACT:\s*", text)[1:]
        for section in sections:
            heading, _, body = section.partition("\n")
            name_match = re.search(r"(?m)^name_ar:\s*(.+?)\s*$", body)
            if not name_match:
                continue
            original = name_match.group(1).strip()
            alias_match = re.search(
                r"(?ms)^aliases_ar:\s*\n(?P<items>(?:\s+-\s+.+\n?)+)", body
            )
            aliases: list[str] = []
            if alias_match:
                aliases = [
                    item.strip()
                    for item in re.findall(r"(?m)^\s+-\s+(.+?)\s*$", alias_match.group("items"))
                    if len(normalize_arabic(item.strip())) >= 4
                ]
            records.append(
                ArtifactRecord(
                    original_name=original,
                    normalized_name=normalize_arabic(original),
                    aliases=tuple(aliases),
                    normalized_aliases=tuple(normalize_arabic(a) for a in aliases),
                    source_heading=f"ARTIFACT: {heading.strip()}",
                )
            )
        return records

    def _build_museum_section_index(self) -> dict[str, dict[str, object]]:
        text = self.museum_path.read_text(encoding="utf-8")
        headings = re.findall(r"(?m)^#{1,3}\s+(.+?)\s*$", text)
        normalized_text = normalize_arabic(text)
        signals = {
            "museum_identity": ("متحف جامعة بيرزيت", "museum.birzeit_university"),
            "museum_sections": ("اقسام ومجموعات", "museum.sections_and_collections"),
            "museum_halls": ("قاعات",),
            "museum_collections": ("المجموعات", "collection."),
            "museum_hours": ("ساعات العمل", "museum_opening_hours"),
            "museum_location": ("الموقع", "located_in"),
            "museum_services": ("الخدمات", "البرامج التعليمية"),
            "museum_tours": ("جولات",),
            "museum_booking": ("الحجز",),
            "museum_photography": ("التصوير",),
            "museum_access": ("امكانية الوصول", "ذوي الاعاقة"),
            "museum_facilities": ("المرافق",),
            "museum_history": ("timeline: museum.birzeit_university", "تاريخ المتحف"),
            "seraj_identity": ("هوية سراج", "robot.siraj"),
        }
        index = {}
        for key, terms in signals.items():
            matched = [
                heading for heading in headings
                if any(normalize_arabic(term) in normalize_arabic(heading) for term in terms)
            ]
            index[key] = {
                "available": any(normalize_arabic(term) in normalized_text for term in terms),
                "headings": matched,
            }
        return index

    def find_artifact(self, normalized_text: str) -> ArtifactRecord | None:
        candidates: list[tuple[int, ArtifactRecord]] = []
        for record in self.artifact_index:
            names = (record.normalized_name, *record.normalized_aliases)
            for name in names:
                if (
                    len(name) >= 4
                    and re.search(rf"(?<![\w]){re.escape(name)}(?![\w])", normalized_text)
                ):
                    candidates.append((len(name), record))
        return max(candidates, key=lambda item: item[0])[1] if candidates else None
