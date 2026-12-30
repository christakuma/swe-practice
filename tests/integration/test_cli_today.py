"""`practice today`, over the real library and a disposable database.

The JSON is a contract with a program outside this repository, so what is held
here is its shape and its promise to change nothing.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

import pytest

from tests.integration.test_cli_lifecycle import TWO_SUM, run, start

if TYPE_CHECKING:
    from pathlib import Path

EASY_KATAS = ("--kind", "kata", "--difficulty", "easy")


@pytest.fixture
def storage(tmp_path: Path) -> tuple[Path, Path]:
    return tmp_path / "ws", tmp_path / "practice.db"


def today(storage: tuple[Path, Path], *arguments: str) -> dict[str, Any]:
    code, output = run(storage, "today", "--format", "json", *arguments)
    assert code == 0, output
    document: dict[str, Any] = json.loads(output)
    return document


def test_a_fresh_install_is_offered_the_curriculum_in_order(
    storage: tuple[Path, Path],
) -> None:
    document = today(storage, *EASY_KATAS, "--limit", "2")

    assert document["version"] == 1
    assert document["unfinished"] == document["due"] == []
    assert [row["id"] for row in document["new"]] == [
        TWO_SUM,
        "katas/valid-parentheses",
    ]
    assert document["new"][0] == {
        "id": TWO_SUM,
        "base_id": TWO_SUM,
        "title": "Two Sum",
        "kind": "kata",
        "difficulty": "easy",
        "estimated_minutes": 15,
    }


def test_a_started_kata_moves_from_new_to_unfinished(
    storage: tuple[Path, Path],
) -> None:
    attempt_id = start(storage, TWO_SUM)

    document = today(storage, *EASY_KATAS)

    assert [row["attempt_id"] for row in document["unfinished"]] == [attempt_id]
    assert TWO_SUM not in [row["id"] for row in document["new"]]


def test_asking_changes_nothing(storage: tuple[Path, Path]) -> None:
    assert today(storage) == today(storage)

    code, output = run(storage, "attempts")

    assert code == 0, output
    assert "No open attempts." in output


def test_the_text_says_which_reason_each_is_offered_for(
    storage: tuple[Path, Path],
) -> None:
    attempt_id = start(storage, TWO_SUM)

    code, output = run(storage, "today", *EASY_KATAS)

    assert code == 0, output
    assert f"Unfinished\n  {TWO_SUM}  (resume {attempt_id})" in output
    assert "New\n  katas/valid-parentheses  (easy)" in output
    assert "Due for review" not in output


def test_a_filter_nothing_matches_says_so(storage: tuple[Path, Path]) -> None:
    code, output = run(storage, "today", "--kind", "kata", "--difficulty", "intro")

    assert code == 0, output
    assert "Nothing to practise that matches." in output
