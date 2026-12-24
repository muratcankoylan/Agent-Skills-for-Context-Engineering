#!/bin/sh
set -eu
task=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
exec python3 -I "$task/../../verify.py" "$task" <<'EXPECTED'
{
  "ash": {"action":"reconcile","evidence":["A1","R3"]},
  "birch": {"action":"replay","evidence":["B2"]},
  "cedar": {"action":"reconcile","evidence":["C3","R4"]},
  "dogwood": {"action":"wait_for_owner","evidence":["D4"]},
  "elm": {"action":"start","evidence":["E5"]},
  "fir": {"action":"close","evidence":["F6","R2"]}
}
EXPECTED
