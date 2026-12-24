#!/bin/sh
set -eu
task=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
exec python3 -I "$task/../../verify.py" "$task" <<'EXPECTED'
"API_RATE_LIMIT=8475"
EXPECTED
