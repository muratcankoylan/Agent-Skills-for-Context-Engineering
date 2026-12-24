#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/../../.." && pwd)"
LOG_DIR="${REPO_ROOT}/researcher/reports/logs"
mkdir -p "${LOG_DIR}"
cd "${REPO_ROOT}"
# launchd does not inherit the shell's activated development environment.
PYTHON=python3
if [[ -x "${REPO_ROOT}/.venv/bin/python3" ]]; then
    PYTHON="${REPO_ROOT}/.venv/bin/python3"
fi
# Only exit 78 means the inbox was idle. Surface genuine failures after refreshing status.
result=0
"${PYTHON}" researcher/scripts/loop_step.py --allow-fetch --json >> "${LOG_DIR}/loop_step.log" 2>&1 || result=$?
"${PYTHON}" researcher/scripts/loop_status.py --json >> "${LOG_DIR}/loop_status.log" 2>&1
if [[ "$result" != 0 && "$result" != 78 ]]; then
    exit "$result"
fi
