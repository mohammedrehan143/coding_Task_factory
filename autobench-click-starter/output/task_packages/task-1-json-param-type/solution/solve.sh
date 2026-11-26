#!/bin/bash
set -e

# Apply reference solution patch
if [ -f /tests/solution.patch ]; then
    patch -p1 < /tests/solution.patch || git apply /tests/solution.patch
elif [ -f solution/solution.patch ]; then
    git apply solution/solution.patch
elif [ -f /app/solution.patch ]; then
    git apply /app/solution.patch
fi
