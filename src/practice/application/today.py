"""What `practice today` offers: unfinished, due, and new, kept apart.

The dashboard already answers *what should I practise today?* and answers it as
one queue. This is the same question asked by something that has to *choose* --
a script, or another program on this machine offering one problem -- and a
chooser needs to know which of three different reasons it is being offered an
exercise for. "You left this half done", "you are about to forget this" and
"this is the next thing to learn" are not positions in one list.

**It reads the answers that exist and computes no second opinion.** Unfinished
is `ListOpenAttempts`, due is `ReviewQueue`'s first half in its order, and new
is its second half in the library's. Nothing here asks a repository anything,
which is why it is a pure function over three results rather than a use case
holding the same five ports again.

**New means never passed, which is narrower than the queue's meaning.** An
exercise leaves the queue when it is *scheduled*, so one that was solved and
walked away from is still in its unseen half. The dashboard marks that row with
the date it was passed and a reader skips it; a program would hand it straight
back as something new. So the attempt log is consulted too, as every other list
has done since Phase 20.

**An exercise with an attempt open is only ever unfinished.** Offering it as due
as well would invite a second attempt at work already under way, which is what
hiding Start behind Resume prevents on every page. An attempt whose workspace
has been collected is the exception: it can only be abandoned, so it is not
offered, and does not stand in the way of starting again.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping

    from practice.application.dto import DueExercise, OpenAttempt
    from practice.application.tracks import Record
    from practice.domain.exercise import Exercise, ExerciseFilter
    from practice.domain.ids import ExerciseId

__all__ = ["Today", "as_json", "plan_today"]


@dataclass(frozen=True, slots=True)
class Today:
    """Three lists, each already in the order worth offering it."""

    unfinished: tuple[OpenAttempt, ...]
    due: tuple[DueExercise, ...]
    new: tuple[DueExercise, ...]

    @property
    def is_empty(self) -> bool:
        return not (self.unfinished or self.due or self.new)

    def first(self, limit: int) -> Today:
        """At most `limit` of each. Of each and not overall, because a long
        backlog of reviews would otherwise be the reason nothing new is offered.
        """
        return Today(
            unfinished=self.unfinished[:limit],
            due=self.due[:limit],
            new=self.new[:limit],
        )


def plan_today(
    *,
    open_attempts: Iterable[OpenAttempt],
    queue: Iterable[DueExercise],
    records: Mapping[ExerciseId, Record],
    criteria: ExerciseFilter,
) -> Today:
    """Sort what could be practised today by the reason for practising it."""
    unfinished = tuple(found for found in open_attempts if found.can_resume)
    under_way = {found.attempt.exercise_id for found in unfinished}
    offered = [
        row
        for row in queue
        if row.exercise.id not in under_way and criteria.matches(row.exercise)
    ]
    return Today(
        unfinished=tuple(
            found
            for found in unfinished
            if found.exercise is not None and criteria.matches(found.exercise)
        ),
        due=tuple(row for row in offered if not row.is_new),
        new=tuple(
            row
            for row in offered
            if row.is_new
            and not (
                (record := records.get(row.exercise.id)) is not None and record.is_done
            )
        ),
    )


def as_json(today: Today) -> dict[str, object]:
    """The same three lists as plain data, for `json.dumps`.

    `version` because the reader is another program, released separately: it can
    then refuse a shape it does not know instead of misreading one.
    """
    return {
        "version": 1,
        "unfinished": [
            {
                **_exercise_json(found.exercise),
                "attempt_id": str(found.attempt.id),
                "started_at": found.attempt.started_at.isoformat(),
            }
            for found in today.unfinished
            if found.exercise is not None
        ],
        "due": [
            {**_exercise_json(row.exercise), "days_overdue": row.days_overdue}
            for row in today.due
        ],
        "new": [_exercise_json(row.exercise) for row in today.new],
    }


def _exercise_json(exercise: Exercise) -> dict[str, object]:
    """`base_id` is the exercise itself unless this is a variant. A reader that
    keeps something per problem wants the problem, not the twist on it.
    """
    variant = exercise.variant
    return {
        "id": str(exercise.id),
        "base_id": str(variant.of if variant is not None else exercise.id),
        "title": exercise.title,
        "kind": exercise.kind.value,
        "difficulty": exercise.difficulty.value,
        "estimated_minutes": exercise.estimated_minutes,
    }
