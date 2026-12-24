#!/usr/bin/env python3
"""Advance the continuous research loop by one step.

A single invocation either:

1. Pulls the oldest inbox item into a new run (if under budget).
2. Advances the oldest active run by exactly one safe state transition.
3. Parks runs that need human or model judgment.
4. Returns exit code 78 when there is no safe work to do.

The loop never invokes LLMs. The CLI requires --allow-fetch to retrieve
HTTP(S) sources. The launchd wrapper enables retrieval.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import urllib.error
import urllib.request
from http.client import HTTPException
from tempfile import TemporaryDirectory
from pathlib import Path
from typing import Any

from loop_common import (
    QUEUE_DIR,
    REPORTS_DIR,
    RESEARCHER,
    ROOT,
    RUNS_DIR,
    append_jsonl,
    categorize_runs,
    load_config,
    load_run_state,
    queue_lock,
    read_jsonl,
    runs_created_today,
    today_utc,
    utc_now,
    write_jsonl,
)


FAILURE_LOG = REPORTS_DIR / "loop-failures.jsonl"
LOOP_EVENTS = REPORTS_DIR / "loop-events.jsonl"
PARKED_FILE = QUEUE_DIR / "parked.jsonl"
DONE_FILE = QUEUE_DIR / "done.jsonl"
QUARANTINE_FILE = QUEUE_DIR / "quarantine.jsonl"
INBOX_FILE = QUEUE_DIR / "inbox.jsonl"
RESEARCH_LOOP = RESEARCHER / "scripts" / "research_loop.py"
USER_AGENT = "context-engineering-researcher/0.1 (+https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering)"
MAX_FETCH_BYTES = 1_500_000


def record_event(event: dict[str, Any]) -> None:
    event = dict(event)
    event["timestamp"] = utc_now()
    append_jsonl(LOOP_EVENTS, event)


def record_failure(event: dict[str, Any]) -> None:
    event = dict(event)
    event["timestamp"] = utc_now()
    append_jsonl(FAILURE_LOG, event)


def failures_today() -> int:
    if not FAILURE_LOG.exists():
        return 0
    today = today_utc()
    count = 0
    for line in FAILURE_LOG.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError:
            continue
        if record.get("timestamp", "").startswith(today):
            count += 1
    return count


def park_run(run_id: str, reason: str) -> None:
    with queue_lock("parked"):
        parked = read_jsonl(PARKED_FILE)
        if any(record.get("run_id") == run_id for record in parked):
            return
        parked.append({"run_id": run_id, "reason": reason, "parked_at": utc_now()})
        write_jsonl(PARKED_FILE, parked)


def unpark_run(run_id: str) -> None:
    with queue_lock("parked"):
        parked = [record for record in read_jsonl(PARKED_FILE) if record.get("run_id") != run_id]
        write_jsonl(PARKED_FILE, parked)


def mark_done(run_id: str, status: str, reason: str) -> None:
    with queue_lock("done"):
        done = read_jsonl(DONE_FILE)
        if any(record.get("run_id") == run_id for record in done):
            return
        done.append({"run_id": run_id, "status": status, "reason": reason, "closed_at": utc_now()})
        write_jsonl(DONE_FILE, done)


def quarantine_source(record: dict[str, Any], reason: str) -> None:
    record = dict(record)
    record["quarantined_at"] = utc_now()
    record["quarantine_reason"] = reason
    with queue_lock("quarantine"):
        append_jsonl(QUARANTINE_FILE, record)


def peek_inbox_item() -> dict[str, Any] | None:
    inbox = read_jsonl(INBOX_FILE)
    if not inbox:
        return None
    inbox.sort(key=lambda record: record.get("discovered_at", ""))
    return inbox[0]


def remove_inbox_item(source_id: str) -> None:
    inbox = read_jsonl(INBOX_FILE)
    inbox = [record for record in inbox if record.get("source_id") != source_id]
    write_jsonl(INBOX_FILE, inbox)


def reap_closed_runs() -> list[dict[str, Any]]:
    events: list[dict[str, Any]] = []
    if not RUNS_DIR.exists():
        return events
    done_ids = {record.get("run_id") for record in read_jsonl(DONE_FILE)}
    for run_dir in sorted(RUNS_DIR.iterdir()):
        if not run_dir.is_dir():
            continue
        state = load_run_state(run_dir)
        if not state or state.get("current_state") != "closed":
            continue
        if run_dir.name in done_ids:
            continue
        unpark_run(run_dir.name)
        mark_done(
            run_dir.name,
            status=state.get("close_status") or "unknown",
            reason=state.get("close_reason") or "",
        )
        events.append({"action": "reaped", "run_id": run_dir.name})
    return events


def init_run(source: dict[str, Any]) -> dict[str, Any]:
    cmd = [
        sys.executable,
        str(RESEARCH_LOOP),
        "init",
        "--title",
        source.get("title") or source.get("url") or "untitled",
        "--url",
        source.get("url", ""),
        "--author-or-org",
        source.get("author_or_org", ""),
        "--source-type",
        normalize_source_type(source.get("source_type")),
        "--reason",
        source.get("candidate_reason", ""),
    ]
    completed = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=False)
    if completed.returncode != 0:
        return {"ok": False, "stderr": completed.stderr.strip(), "stdout": completed.stdout.strip()}
    run_relative = completed.stdout.strip().splitlines()[-1] if completed.stdout.strip() else ""
    return {"ok": True, "run_relative": run_relative}


def normalize_source_type(value: str | None) -> str:
    allowed = {"paper", "engineering_blog", "documentation", "benchmark", "code", "talk", "other"}
    if isinstance(value, str) and value in allowed:
        return value
    return "other"


def fetch_url(url: str, dest_dir: Path) -> dict[str, Any]:
    if not url.lower().startswith(("http://", "https://")):
        return {"ok": False, "error": f"unsupported url scheme: {url[:32]}", "url": url}
    dest_dir.mkdir(parents=True, exist_ok=True)
    safe_name = re.sub(r"[^A-Za-z0-9._-]+", "-", url).strip("-")[:120] or "source"
    target = dest_dir / f"{safe_name}.html"
    try:
        request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "text/html,*/*"})
        with urllib.request.urlopen(request, timeout=30) as response:
            final_url = getattr(response, "url", url)
            if not final_url.lower().startswith(("http://", "https://")):
                return {"ok": False, "error": "redirect changed scheme", "url": final_url}
            content_type = response.headers.get("Content-Type", "")
            if response.status != 200:
                return {"ok": False, "error": f"http {response.status}", "url": url}
            data = response.read(MAX_FETCH_BYTES + 1)
            expected = response.headers.get("Content-Length")
            if len(data) > MAX_FETCH_BYTES:
                return {"ok": False, "error": "response exceeds byte limit", "url": url}
            if not data or (expected is not None and int(expected) != len(data)):
                return {"ok": False, "error": "empty or incomplete response", "url": url}
            target.write_bytes(data)
            return {
                "ok": True,
                "path": str(target),
                "bytes": len(data),
                "content_type": content_type,
                "final_url": final_url,
            }
    except urllib.error.HTTPError as exc:
        return {"ok": False, "error": f"http {exc.code}", "url": url}
    except urllib.error.URLError as exc:
        return {"ok": False, "error": f"network error: {exc.reason}", "url": url}
    except (OSError, HTTPException, ValueError) as exc:
        return {"ok": False, "error": str(exc), "url": url}


def advance_initialized(run_dir: Path, state: dict[str, Any], allow_fetch: bool) -> dict[str, Any]:
    url = state.get("source_url")
    run_id = run_dir.name
    if not url:
        park_run(run_id, "no source URL on run-state.json")
        return {"action": "parked", "run_id": run_id, "reason": "no source URL"}
    if not allow_fetch:
        park_run(run_id, "automatic retrieval disabled; needs manual retrieve")
        return {"action": "parked", "run_id": run_id, "reason": "fetch disabled"}
    # The retrieve command owns both the evidence copy and the queue receipt.
    # Staging outside the run also keeps a failed transfer out of evidence/raw.
    with TemporaryDirectory() as stage:
        fetched = fetch_url(url, Path(stage))
        if not fetched["ok"]:
            park_run(run_id, f"retrieval failed: {fetched['error']}")
            record_failure({"phase": "retrieval", "run_id": run_id, "url": url, "error": fetched["error"]})
            return {"action": "parked", "run_id": run_id, "reason": fetched["error"]}
        notes = f"GET {fetched['final_url']} ({fetched['bytes']} bytes, {fetched['content_type']})"
        completed = subprocess.run(
            [sys.executable, str(RESEARCH_LOOP), "retrieve", "--run-dir", str(run_dir),
             "--if-initialized", "--file", fetched["path"], "--notes", notes],
            cwd=ROOT, capture_output=True, text=True, check=False,
        )
    if completed.returncode == 78:
        return {"action": "no-op", "run_id": run_id, "reason": "run advanced during retrieval"}
    if completed.returncode != 0:
        record_failure(
            {"phase": "retrieve-state", "run_id": run_id, "stderr": completed.stderr.strip()}
        )
        park_run(run_id, "could not record retrieved state")
        return {"action": "parked", "run_id": run_id, "reason": "state transition failed"}
    return {"action": "advanced", "run_id": run_id, "to_state": "retrieved", "bytes": fetched.get("bytes")}


def advance_retrieved(run_dir: Path) -> dict[str, Any]:
    run_id = run_dir.name
    park_run(run_id, "needs source evaluation by human or judge agent")
    return {"action": "parked", "run_id": run_id, "reason": "needs evaluation"}


def advance_run(run_dir: Path, allow_fetch: bool) -> dict[str, Any]:
    state = load_run_state(run_dir)
    if not state:
        park_run(run_dir.name, "missing run-state.json")
        return {"action": "parked", "run_id": run_dir.name, "reason": "missing state"}
    current = state.get("current_state")
    if current == "initialized":
        return advance_initialized(run_dir, state, allow_fetch)
    if current == "retrieved":
        return advance_retrieved(run_dir)
    if current in {"evaluated", "proposed", "novelty_checked", "validated"}:
        park_run(run_dir.name, f"needs human or model action from state {current}")
        return {"action": "parked", "run_id": run_dir.name, "reason": f"needs action from {current}"}
    if current == "pr_ready":
        park_run(run_dir.name, "PR is ready for human merge approval")
        return {"action": "parked", "run_id": run_dir.name, "reason": "needs merge approval"}
    if current == "closed":
        unpark_run(run_dir.name)
        mark_done(
            run_dir.name,
            status=state.get("close_status") or "unknown",
            reason=state.get("close_reason") or "",
        )
        return {"action": "closed", "run_id": run_dir.name}
    park_run(run_dir.name, f"unknown current state {current}")
    return {"action": "parked", "run_id": run_dir.name, "reason": f"unknown state {current}"}


def loop_step(config: dict[str, Any], allow_fetch: bool) -> dict[str, Any]:
    budgets = config.get("budgets", {})
    max_active = budgets.get("max_active_runs", 3)
    max_runs_today = budgets.get("max_runs_per_day", 6)
    max_failures = budgets.get("max_failures_per_day", 5)
    max_parked = budgets.get("max_parked", 12)
    # `mode` governs future LLM-judge feeds, not stdlib HTTP retrieval. Retrieval is
    # controlled by --allow-fetch alone so the daemon can stage evidence without
    # incurring paid-API spend.

    reaped = reap_closed_runs()
    for event in reaped:
        record_event({"phase": "reap", **event})

    if failures_today() >= max_failures:
        record_event({"action": "stop", "reason": "failure budget exceeded"})
        return {"ok": True, "action": "stop", "reason": "failure budget exceeded"}

    buckets = categorize_runs()
    active = buckets["active"]
    parked = read_jsonl(PARKED_FILE)
    if len(parked) >= max_parked:
        record_event({"action": "stop", "reason": "parked queue full"})
        return {"ok": True, "action": "stop", "reason": "parked queue full"}

    if len(active) < max_active and runs_created_today() < max_runs_today:
        with queue_lock("inbox"):
            # Re-check budgets inside the lock so concurrent loop_step invocations
            # cannot both pass the pre-check and exceed max_active/max_per_day.
            current_buckets = categorize_runs()
            if (
                len(current_buckets["active"]) < max_active
                and runs_created_today() < max_runs_today
            ):
                source = peek_inbox_item()
                if source:
                    init = init_run(source)
                    if not init.get("ok"):
                        remove_inbox_item(source.get("source_id"))
                        quarantine_source(
                            source,
                            reason=f"init failed: {init.get('stderr', '')[:200]}",
                        )
                        record_failure(
                            {
                                "phase": "init",
                                "source": source.get("url"),
                                "stderr": init.get("stderr"),
                            }
                        )
                        record_event({"action": "init-failed", "source": source.get("url")})
                        return {"ok": True, "action": "init-failed", "source": source.get("url")}
                    remove_inbox_item(source.get("source_id"))
                    event = {
                        "action": "initialized",
                        "source": source.get("url"),
                        "run": init.get("run_relative"),
                    }
                    record_event(event)
                    return {"ok": True, **event}

    if not active:
        record_event({"action": "no-op", "reason": "no active runs and inbox empty or budget reached"})
        return {"ok": True, "action": "no-op"}

    active.sort(key=lambda path: load_run_state(path).get("updated_at", "") if load_run_state(path) else "")
    target = active[0]
    result = advance_run(target, allow_fetch)
    record_event({"phase": "advance", **result})
    return {"ok": True, **result}


def main() -> int:
    parser = argparse.ArgumentParser(description="Advance the continuous research loop by one step")
    parser.add_argument("--allow-fetch", action="store_true", help="permit HTTP GET retrieval of source URLs")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    config = load_config()
    with queue_lock("step"):
        result = loop_step(config, args.allow_fetch)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"loop_step: {result.get('action')} {result.get('reason') or ''}".strip())
    if result.get("action") == "no-op":
        return 78
    return 0


if __name__ == "__main__":
    sys.exit(main())
