import pytest
from autobench.task_factory import TaskCandidate, select_diverse_tasks


def candidate(n, axis):
    return TaskCandidate(str(n), f"Task {n}", axis, {})


def test_selects_five_distinct_behavior_axes():
    values = [candidate(i, f"axis-{i}") for i in range(5)]
    assert len(select_diverse_tasks(values)) == 5


def test_fails_if_not_enough_distinct_axes():
    values = [candidate(i, "same") for i in range(5)]
    with pytest.raises(ValueError):
        select_diverse_tasks(values)
