#!/bin/sh
set -eu
task=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
exec python3 -I "$task/../../verify.py" "$task" <<'EXPECTED'
{
  "A2": {
    "action": "flag",
    "receipts": [
      "21"
    ]
  },
  "A3": {
    "action": "recover",
    "receipts": []
  },
  "B2": {
    "action": "review",
    "receipts": []
  },
  "B3": {
    "action": "trace",
    "receipts": []
  },
  "C2": {
    "action": "flag",
    "receipts": [
      "12"
    ]
  },
  "C3": {
    "action": "trace",
    "receipts": []
  },
  "D2": {
    "action": "retain",
    "receipts": [
      "45"
    ]
  },
  "D3": {
    "action": "recover",
    "receipts": []
  }
}
EXPECTED
