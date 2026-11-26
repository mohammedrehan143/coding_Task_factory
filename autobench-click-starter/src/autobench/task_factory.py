from dataclasses import dataclass


@dataclass
class TaskCandidate:
    task_id: str
    title: str
    behavior_axis: str
    spec: dict


def select_diverse_tasks(candidates: list[TaskCandidate], count: int = 5) -> list[TaskCandidate]:
    """Select candidates with distinct behavior axes; fail closed if too few exist."""
    selected: list[TaskCandidate] = []
    used_axes: set[str] = set()
    for candidate in candidates:
        if candidate.behavior_axis in used_axes:
            continue
        selected.append(candidate)
        used_axes.add(candidate.behavior_axis)
        if len(selected) == count:
            break
    if len(selected) != count:
        raise ValueError(
            f"Need {count} distinct feature tasks; found {len(selected)} distinct behavior axes."
        )
    return selected
