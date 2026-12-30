"""`plan_today`: the three reasons to practise something, and which one applies.

Every case is a disagreement between two of the reads it joins, because those
are the only places it decides anything: an exercise that is due *and* open, one
the queue calls new *and* the log calls passed, an attempt that is open and
cannot be resumed.
"""

from __future__ import annotations

import json
from datetime import date, timedelta
from typing import TYPE_CHECKING, Any

from practice.application.dto import DueExercise, OpenAttempt
from practice.application.today import Today, as_json, plan_today
from practice.application.tracks import records_of
from practice.domain.exercise import (
    Difficulty,
    ExerciseFilter,
    ExerciseKind,
    Variant,
)
from tests.fakes import a_kata
from tests.unit.application.helpers import (
    a_list_open_attempts,
    a_review_queue,
    a_start_attempt,
    an_environment,
)
from tests.unit.application.test_progress import finished
from tests.unit.application.test_review import KATA, SCENARIO, _a_card

if TYPE_CHECKING:
    from tests.unit.application.helpers import World

ANYTHING = ExerciseFilter()


def the_plan(world: World, criteria: ExerciseFilter = ANYTHING) -> Today:
    return plan_today(
        open_attempts=a_list_open_attempts(world)(),
        queue=a_review_queue(world)(),
        records=records_of(world.attempts.completed()),
        criteria=criteria,
    )


def ids(today: Today) -> tuple[list[str], list[str], list[str]]:
    return (
        [str(found.attempt.exercise_id) for found in today.unfinished],
        [str(row.exercise.id) for row in today.due],
        [str(row.exercise.id) for row in today.new],
    )


def test_a_fresh_library_is_all_new() -> None:
    assert ids(the_plan(an_environment())) == ([], [], [str(SCENARIO), str(KATA)])


def test_a_due_card_is_a_review_and_not_new() -> None:
    world = an_environment()
    world.reviews.save_card(_a_card(KATA, world.clock.today() - timedelta(days=4)))

    today = the_plan(world)

    assert ids(today) == ([], [str(KATA)], [str(SCENARIO)])
    assert today.due[0].days_overdue == 4


def test_an_open_attempt_is_unfinished_and_nothing_else() -> None:
    """Due as well, and offering it twice would start a second attempt at it."""
    world = an_environment()
    world.reviews.save_card(_a_card(KATA, world.clock.today()))
    a_start_attempt(world)(KATA)

    assert ids(the_plan(world)) == ([str(KATA)], [], [str(SCENARIO)])


def test_an_attempt_that_cannot_be_resumed_does_not_block_starting_again() -> None:
    world = an_environment()
    a_start_attempt(world)(KATA)
    (found,) = a_list_open_attempts(world)()

    today = plan_today(
        open_attempts=[
            OpenAttempt(found.attempt, found.exercise, workspace_on_disk=False)
        ],
        queue=a_review_queue(world)(),
        records={},
        criteria=ANYTHING,
    )

    assert ids(today) == ([], [], [str(SCENARIO), str(KATA)])


def test_an_exercise_passed_and_never_scheduled_is_not_new() -> None:
    """The queue still lists it, because no schedule button was pressed."""
    world = an_environment()
    world.attempts.save(finished(a_kata()))

    assert str(KATA) in [str(row.exercise.id) for row in a_review_queue(world)()]
    assert ids(the_plan(world)) == ([], [], [str(SCENARIO)])


def test_an_exercise_only_ever_failed_is_still_new() -> None:
    world = an_environment()
    world.attempts.save(finished(a_kata(), passed=False))

    assert str(KATA) in ids(the_plan(world))[2]


def test_the_filter_applies_to_every_list() -> None:
    world = an_environment()
    a_start_attempt(world)(SCENARIO)
    world.reviews.save_card(_a_card(KATA, world.clock.today()))

    katas = the_plan(world, ExerciseFilter(kinds=frozenset({ExerciseKind.KATA})))
    assert ids(katas) == ([], [str(KATA)], [])

    hard = the_plan(world, ExerciseFilter(difficulties=frozenset({Difficulty.HARD})))
    assert hard.is_empty


def test_the_limit_is_on_each_list() -> None:
    """A backlog of reviews must not be why nothing new is offered."""
    today = the_plan(an_environment())
    row = today.new[0]

    limited = Today(unfinished=(), due=(row, row), new=(row, row)).first(1)

    assert (len(limited.due), len(limited.new)) == (1, 1)
    assert not limited.is_empty


def written(today: Today) -> dict[str, Any]:
    """Through `json` and back, which is also the proof that it can be written."""
    document: dict[str, Any] = json.loads(json.dumps(as_json(today)))
    return document


def test_json_names_the_attempt_to_resume_and_the_days_overdue() -> None:
    world = an_environment()
    attempt = a_start_attempt(world)(SCENARIO).attempt
    world.reviews.save_card(_a_card(KATA, world.clock.today() - timedelta(days=2)))

    document = written(the_plan(world))

    assert document["version"] == 1
    assert document["new"] == []
    (unfinished,) = document["unfinished"]
    assert unfinished["id"] == str(SCENARIO)
    assert unfinished["attempt_id"] == str(attempt.id)
    (due,) = document["due"]
    assert (due["id"], due["base_id"], due["days_overdue"]) == (str(KATA), str(KATA), 2)


def test_json_names_the_problem_a_variant_varies() -> None:
    twist = a_kata(
        exercise_id="variants/two-sum-sorted",
        variant=Variant(of=KATA, twist="The list is sorted."),
    )
    today = date(2026, 10, 2)
    row = DueExercise(exercise=twist, card=_a_card(twist.id, today), today=today)

    (due,) = written(Today(unfinished=(), due=(row,), new=()))["due"]

    assert due["id"] == "variants/two-sum-sorted"
    assert due["base_id"] == str(KATA)
