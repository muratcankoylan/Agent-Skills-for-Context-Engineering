#!/bin/sh
set -eu
task=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
exec python3 -I "$task/../../verify.py" "$task" <<'EXPECTED'
{
  "poster": {
    "action": "stop"
  },
  "captions": {
    "action": "keep"
  },
  "lineup": {
    "action": "discard"
  },
  "snapshot": {
    "action": "keep"
  },
  "layout": {
    "action": "discard"
  },
  "backup": {
    "action": "screen"
  },
  "print": {
    "action": "stop"
  },
  "sms": {
    "action": "investigate"
  },
  "venue": {
    "action": "escalate"
  },
  "glossary": {
    "action": "continue"
  },
  "pack": {
    "action": "pause"
  },
  "seal": {
    "action": "pause"
  },
  "cover": {
    "action": "pause"
  },
  "save": {
    "action": "log"
  }
}
EXPECTED
