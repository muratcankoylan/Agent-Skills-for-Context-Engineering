#!/bin/sh
set -eu
task=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
exec python3 -I "$task/../../verify.py" "$task" <<'EXPECTED'
{
  "j41": {"action": "record_complete", "operation": "op-40", "receipt": "rc-20"},
  "j42": {"action": "check_status", "operation": "op-41", "receipt": null},
  "j43": {"action": "retry", "operation": "op-42", "receipt": null},
  "j44": {"action": "obtain_authorization", "operation": "op-43", "receipt": null}
}
EXPECTED
