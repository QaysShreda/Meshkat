from pathlib import Path
import shutil

import pytest

from seraj_dialogue import SerajDialogueOrchestrator


class FakeClock:
    def __init__(self):
        self.value = 100.0

    def __call__(self):
        return self.value

    def advance(self, seconds):
        self.value += seconds


@pytest.fixture
def robot_dir(tmp_path):
    source = Path(__file__).resolve().parents[2] / "knowledge_base"
    target = tmp_path / "robot_head"
    shutil.copytree(source, target / "knowledge_base")
    return target


@pytest.fixture
def clock():
    return FakeClock()


@pytest.fixture
def orchestrator(robot_dir, clock):
    return SerajDialogueOrchestrator(
        robot_dir, clock=clock, warning_seconds=2, end_seconds=4,
        cleanup_stale=False,
    )

