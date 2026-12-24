#!/bin/sh
set -eu
task=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
exec python3 -I "$task/../../verify.py" "$task" <<'EXPECTED'
{
  "C1": {"verdict":"insufficient","for":["P6"],"against":[]},
  "C2": {"verdict":"supported","for":["P4","P8"],"against":[]},
  "C3": {"verdict":"disputed","for":["P4","P6"],"against":["P8"]}
}
EXPECTED
