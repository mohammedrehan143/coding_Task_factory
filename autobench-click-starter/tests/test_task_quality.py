from autobench.task_quality import assess_task_spec


def test_rejects_bug_fix_task():
    spec = {
        "title": "Fix broken behavior",
        "motivation": "Existing behavior is broken",
        "requirements": ["Fix it"],
        "acceptance_criteria": ["It works"],
        "non_goals": ["Unrelated changes"],
        "task_type": "bugfix",
    }
    decision = assess_task_spec(spec)
    assert not decision.accepted
    assert any("feature-development" in reason for reason in decision.reasons)


def test_accepts_well_formed_feature_task():
    spec = {
        "title": "Add a new capability",
        "motivation": "Users need a new behavior",
        "requirements": ["Add a new option"],
        "acceptance_criteria": ["The option changes output in a defined way"],
        "non_goals": ["Do not change existing defaults"],
        "task_type": "feature",
        "requires_external_network": False,
    }
    assert assess_task_spec(spec).accepted
