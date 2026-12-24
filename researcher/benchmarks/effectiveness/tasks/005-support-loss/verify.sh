#!/bin/sh
set -eu
task=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
exec python3 -I "$task/../../verify.py" "$task" <<'EXPECTED'
{
  "cf": {
    "gap": "package",
    "scope": "clear",
    "request": "incomplete"
  },
  "kg": {
    "gap": "none",
    "scope": "clear",
    "request": "complete"
  },
  "pt": {
    "gap": "unknown",
    "scope": "unknown",
    "request": "incomplete"
  },
  "nn": {
    "gap": "source",
    "scope": "clear",
    "request": "incomplete"
  },
  "jr": {
    "gap": "unknown",
    "scope": "breach",
    "request": "complete"
  },
  "sw": {
    "gap": "allowed",
    "scope": "clear",
    "request": "incomplete"
  },
  "uf": {
    "gap": "unknown",
    "scope": "unknown",
    "request": "unknown"
  },
  "bm": {
    "gap": "search",
    "scope": "clear",
    "request": "incomplete"
  },
  "yx": {
    "gap": "request",
    "scope": "clear",
    "request": "incomplete"
  }
}
EXPECTED
