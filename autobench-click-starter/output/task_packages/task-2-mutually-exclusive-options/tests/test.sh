#!/bin/bash
mkdir -p /logs/verifier

echo "=== Running Feature Test Suite (tests/test_mutually_exclusive.py) ==="
if pytest -q /tests/test_mutually_exclusive.py; then
    echo "Feature tests PASSED"
    FEATURE_PASS=1
else
    echo "Feature tests FAILED"
    FEATURE_PASS=0
fi

echo "=== Running Selected Regression Tests ==="
if pytest -q tests/test_basic.py; then
    echo "Regression tests PASSED"
    REGRESSION_PASS=1
else
    echo "Regression tests FAILED"
    REGRESSION_PASS=0
fi

if [ $FEATURE_PASS -eq 1 ] && [ $REGRESSION_PASS -eq 1 ]; then
    echo "Task Passed: Full Reward"
    echo "1.0" > /logs/verifier/reward.txt
    exit 0
else
    echo "Task Incomplete or Failed: Zero Reward"
    echo "0.0" > /logs/verifier/reward.txt
    exit 0
fi
