"""
Offline batch processing demo with synthetic inputs and mock responses.

Use a private local workspace with one pipeline writer. The working directory
and parents of configured storage roots are trusted. This demo checks existing
entries and publishes each file atomically. It cannot protect against concurrent
untrusted writers replacing directories. Use a fresh batch ID after changes
because cache hits depend on file presence alone.

Use when:
    - Building a new batch processing pipeline with structured LLM outputs
    - Prototyping an acquire -> prepare -> process -> parse -> render workflow
    - Need a file-system-based state machine for pipeline stage tracking

Usage:
    python pipeline_template.py acquire --batch-id 2025-01-15
    python pipeline_template.py prepare --batch-id 2025-01-15
    python pipeline_template.py process --batch-id 2025-01-15 --workers 10
    python pipeline_template.py parse --batch-id 2025-01-15
    python pipeline_template.py render --batch-id 2025-01-15
    python pipeline_template.py all --batch-id 2025-01-15
    python pipeline_template.py clean --batch-id 2025-01-15 --clean-stage process
    python pipeline_template.py estimate --batch-id 2025-01-15

Programmatic usage:
    from pipeline_template import stage_acquire, stage_prepare, stage_process
    stage_acquire("2025-01-15", limit=5)
    stage_prepare("2025-01-15")
    stage_process("2025-01-15", model="claude-sonnet-4-6", max_workers=3)
"""

import argparse
import json
import os
import re
import stat
import tempfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field, asdict
from datetime import date
from pathlib import Path
from typing import Any

__all__ = [
    "Item",
    "ParsedResult",
    "stage_acquire",
    "stage_prepare",
    "stage_process",
    "stage_parse",
    "stage_render",
    "stage_clean",
    "stage_estimate",
    "parse_response",
    "get_batch_dir",
    "get_item_dir",
    "get_output_dir",
]


# -----------------------------------------------------------------------------
# Configuration - Customize for your use case
# -----------------------------------------------------------------------------

DATA_DIR = Path("data")
OUTPUT_DIR = Path("output")

# Prompt template with structured output requirements
PROMPT_TEMPLATE = """Analyze the following content and provide your response in exactly this format.

## Summary
[2-3 sentence summary of the content]

## Key Points
- [Point 1]
- [Point 2]
- [Point 3]

## Score
Rating: [1-10]
Confidence: [low/medium/high]

## Reasoning
[Explanation of your analysis]

Follow this format exactly because I will be parsing it programmatically.

---

# Content to Analyze

Title: {title}

{content}
"""


# -----------------------------------------------------------------------------
# Data Structures
# -----------------------------------------------------------------------------

@dataclass
class Item:
    """Represents a single item to process through the pipeline.

    Use when: creating items during the acquire stage or loading raw data
    from any source (API, database, file system).
    """

    id: str
    title: str
    content: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class ParsedResult:
    """Structured result from LLM response parsing.

    Use when: extracting structured data from free-text LLM responses
    during the parse stage.
    """

    summary: str = ""
    key_points: list[str] = field(default_factory=list)
    score: int | None = None
    confidence: str = ""
    reasoning: str = ""
    parse_errors: list[str] = field(default_factory=list)


# -----------------------------------------------------------------------------
# Path Utilities
# -----------------------------------------------------------------------------

def _identifier(value: str) -> str:
    """Batch IDs and source-supplied item IDs are names, never paths."""
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", value):
        raise ValueError("IDs must contain only ASCII letters, digits, underscores or hyphens")
    if os.name == "nt":
        is_reserved = os.path.isreserved(value) if hasattr(os.path, "isreserved") else Path(value).is_reserved()
        if is_reserved:
            raise ValueError("reserved Windows device name")
    return value


def _checked(path: Path, *, directory: bool) -> Path:
    """Reject dangling links, junctions, special files and aliased file data."""
    try:
        info = path.lstat()
    except FileNotFoundError:
        return path
    if getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError(f"linked storage entry: {path}")
    if directory:
        valid = stat.S_ISDIR(info.st_mode)
    else:
        valid = stat.S_ISREG(info.st_mode) and info.st_nlink == 1
    if not valid:
        raise ValueError(f"unexpected storage entry: {path}")
    return path


def _batch_path(root: Path, batch_id: str) -> Path:
    _checked(root, directory=True)
    return _checked(root / _identifier(batch_id), directory=True)


def _file(directory: Path, filename: str) -> Path:
    # Leaf names are fixed by each stage. Keep them single components if customized.
    if not re.fullmatch(r"[a-z_]+\.[a-z]+", filename):
        raise ValueError("invalid stage filename")
    return _checked(directory / filename, directory=False)


def _items(batch_dir: Path) -> list[Path]:
    items = []
    for entry in sorted(batch_dir.iterdir()):
        if stat.S_ISREG(entry.lstat().st_mode):
            continue
        _identifier(entry.name)
        items.append(_checked(entry, directory=True))
    return items


def _write(path: Path, text: str) -> None:
    stream = tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=path.parent, delete=False
    )
    temporary = Path(stream.name)
    try:
        with stream:
            stream.write(text)
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def get_batch_dir(batch_id: str) -> Path:
    """Get the data directory for a batch.

    Use when: resolving the root directory for a specific batch run.
    """
    return _batch_path(DATA_DIR, batch_id)


def get_item_dir(batch_id: str, item_id: str) -> Path:
    """Get the directory for a specific item.

    Use when: locating stage output files for a single pipeline item.
    """
    return _checked(get_batch_dir(batch_id) / _identifier(item_id), directory=True)


def get_output_dir(batch_id: str) -> Path:
    """Get the output directory for a batch.

    Use when: writing final rendered outputs (HTML, reports, etc.).
    """
    return _batch_path(OUTPUT_DIR, batch_id)


# -----------------------------------------------------------------------------
# Stage: Acquire
# -----------------------------------------------------------------------------

def stage_acquire(batch_id: str, limit: int | None = None) -> list[Path]:
    """Stage 1: Acquire raw data from sources.

    Use when: fetching data from APIs, databases, or file systems
    and persisting it as raw.json per item for downstream stages.

    Output: {batch_dir}/{item_id}/raw.json
    Returns: List of item directories that were acquired.
    """
    batch_dir = get_batch_dir(batch_id)
    if limit is not None and (type(limit) is not int or limit < 0):
        raise ValueError("limit must be a nonnegative integer")

    # CUSTOMIZE: Replace with your data acquisition logic
    items = fetch_items_from_source(limit)
    for item in items:
        _identifier(item.id)
    batch_dir.mkdir(parents=True, exist_ok=True)

    acquired_dirs: list[Path] = []
    for item in items:
        item_dir = get_item_dir(batch_id, item.id)
        item_dir.mkdir(exist_ok=True)

        raw_file = _file(item_dir, "raw.json")
        if not raw_file.exists():
            _write(raw_file, json.dumps(asdict(item), indent=2))
            print(f"Acquired: {item.id}")
        else:
            print(f"Cached: {item.id}")

        acquired_dirs.append(item_dir)

    print(f"\nAcquire complete. {len(items)} items in {batch_dir}")
    return acquired_dirs


def fetch_items_from_source(limit: int | None = None) -> list[Item]:
    """CUSTOMIZE: Implement your data fetching logic here.

    Use when: pulling raw items from your specific data source.
    Replace this with actual API calls, database queries, etc.
    """
    # Example: Generate sample items
    items: list[Item] = []
    for i in range(10 if limit is None else limit):
        items.append(Item(
            id=f"item-{i:04d}",
            title=f"Sample Item {i}",
            content=f"This is sample content for item {i}. " * 10,
            metadata={"source": "example", "index": i},
        ))
    return items


# -----------------------------------------------------------------------------
# Stage: Prepare
# -----------------------------------------------------------------------------

def stage_prepare(batch_id: str) -> int:
    """Stage 2: Generate prompts from raw data.

    Use when: transforming raw acquired data into LLM-ready prompts
    using the configured PROMPT_TEMPLATE.

    Output: {batch_dir}/{item_id}/prompt.md
    Returns: Number of items prepared.
    """
    batch_dir = get_batch_dir(batch_id)
    prepared_count = 0

    for item_dir in _items(batch_dir):
        raw_file = _file(item_dir, "raw.json")
        prompt_file = _file(item_dir, "prompt.md")

        if not raw_file.exists():
            continue

        if prompt_file.exists():
            continue

        with raw_file.open(encoding="utf-8") as f:
            item_data: dict[str, Any] = json.load(f)

        prompt = generate_prompt(item_data)

        _write(prompt_file, prompt)

        prepared_count += 1
        print(f"Prepared: {item_dir.name}")

    print(f"\nPrepare complete. {prepared_count} items prepared.")
    return prepared_count


def generate_prompt(item_data: dict[str, Any]) -> str:
    """Generate prompt from item data using template.

    Use when: converting a raw item dict into a formatted prompt string.
    """
    return PROMPT_TEMPLATE.format(
        title=item_data.get("title", "Untitled"),
        content=item_data.get("content", ""),
    )


# -----------------------------------------------------------------------------
# Stage: Process
# -----------------------------------------------------------------------------

def stage_process(
    batch_id: str,
    model: str = "claude-sonnet-4-6",
    max_workers: int = 5,
) -> list[tuple[str, int, str | None]]:
    """Stage 3: Cache mock responses locally. There are no API calls.

    Output: {batch_dir}/{item_id}/response.md
    Returns: List of (item_id, char_count, error_or_none) tuples.
    """
    batch_dir = get_batch_dir(batch_id)
    if type(max_workers) is not int or max_workers <= 0:
        raise ValueError("workers must be a positive integer")

    # Collect items needing processing
    to_process: list[tuple[Path, str]] = []
    for item_dir in _items(batch_dir):
        prompt_file = _file(item_dir, "prompt.md")
        response_file = _file(item_dir, "response.md")

        if prompt_file.exists() and not response_file.exists():
            to_process.append((item_dir, prompt_file.read_text(encoding="utf-8")))

    if not to_process:
        print("No items to process.")
        return []

    print(f"Generating mock responses for {len(to_process)} items with {max_workers} workers...")

    results: list[tuple[str, int, str | None]] = []

    def process_one(args: tuple[Path, str]) -> tuple[str, int, str | None]:
        item_dir, prompt = args
        response_file = _file(item_dir, "response.md")

        try:
            response = call_llm(prompt, model)
            _write(response_file, response)

            return (item_dir.name, len(response), None)
        except Exception as e:
            return (item_dir.name, 0, str(e))

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(process_one, item): item for item in to_process}

        for future in as_completed(futures):
            item_id, chars, error = future.result()
            results.append((item_id, chars, error))
            if error:
                print(f"  {item_id}: Error - {error}")
            else:
                print(f"  {item_id}: Done ({chars} chars)")

    failures = sum(error is not None for _, _, error in results)
    print(f"\nProcess complete. {len(results) - failures} succeeded, {failures} failed.")
    return results


def call_llm(prompt: str, model: str) -> str:
    """Return a fixed parser fixture. Neither argument is sent to a model."""
    return """## Summary
Mock output. No model ran. The score and confidence are synthetic parser inputs.

## Key Points
- Sample list item
- Another sample list item

## Score
Rating: 7
Confidence: medium

## Reasoning
Fixed text for the local parsing demo.
"""


# -----------------------------------------------------------------------------
# Stage: Parse
# -----------------------------------------------------------------------------

def stage_parse(batch_id: str) -> list[dict[str, Any]]:
    """Stage 4: Extract structured data from LLM responses.

    Use when: converting free-text LLM responses into structured
    ParsedResult objects for aggregation and rendering.

    Output: {batch_dir}/{item_id}/parsed.json
    Returns: One diagnostic row per available response. Check parse_errors
             before consuming a row and reconcile missing IDs separately.
    """
    batch_dir = get_batch_dir(batch_id)
    all_results: list[dict[str, Any]] = []

    agg_file = _file(batch_dir, "all_results.json")
    for item_dir in _items(batch_dir):
        response_file = _file(item_dir, "response.md")
        parsed_file = _file(item_dir, "parsed.json")

        if not response_file.exists():
            continue

        try:
            response = response_file.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            result = ParsedResult(parse_errors=["Response is not valid UTF-8"])
        else:
            result = parse_response(response)

        _write(parsed_file, json.dumps(asdict(result), indent=2))

        all_results.append({
            "id": item_dir.name,
            **asdict(result),
        })

        error_count = len(result.parse_errors)
        print(f"Parsed demo: {item_dir.name} (errors={error_count})")

    # Save aggregated results
    _write(agg_file, json.dumps(all_results, indent=2))

    print(f"\nParse complete. Results saved to {agg_file}")
    return all_results


def parse_response(text: str) -> ParsedResult:
    """Parse the four sections requested by PROMPT_TEMPLATE.

    A rejected response retains diagnostics but never supplies a usable score.
    Only the Score section contains fields. Other sections can mention ratings
    or confidence in prose without affecting their values.
    """
    if not isinstance(text, str):
        return ParsedResult(parse_errors=["Response must be text"])

    required = ("summary", "key points", "score", "reasoning")
    sections: dict[str, list[str]] = {}
    current = None
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        heading = line.lstrip("#").strip().removesuffix(":").strip().lower()
        if line.startswith("#") or heading in required:
            if heading not in required:
                return ParsedResult(parse_errors=["Unexpected section"])
            if heading in sections:
                return ParsedResult(parse_errors=[f"Duplicate section: {heading}"])
            current = heading
            sections[current] = []
        elif current is None:
            return ParsedResult(parse_errors=["Unexpected text before first section"])
        else:
            sections[current].append(line)

    errors = [f"Missing or empty section: {key}" for key in required if not sections.get(key)]
    if errors:
        return ParsedResult(parse_errors=errors)

    points = []
    for line in sections["key points"]:
        if line[0] not in "-*" or len(line) < 3 or not line[1].isspace():
            return ParsedResult(parse_errors=["Key Points requires a nonempty list of bullets"])
        points.append(line[1:].strip())

    fields = {}
    for line in sections["score"]:
        # Accept Markdown emphasis around the label or the label and colon.
        label, separator, value = line.partition(":")
        if label.startswith("**") and value.startswith("**"):
            label, value = label[2:], value[2:]
        elif label.startswith("**") and label.endswith("**"):
            label = label[2:-2]
        key = label.strip().lower()
        if not separator or key not in ("rating", "confidence"):
            return ParsedResult(parse_errors=["Expected Rating and Confidence in Score"])
        if key in fields:
            return ParsedResult(parse_errors=[f"Duplicate score field: {key}"])
        fields[key] = value.strip()

    rating = fields.get("rating", "")
    confidence = fields.get("confidence", "").lower()
    if rating not in {str(n) for n in range(1, 11)}:
        errors.append("Rating must be an integer from 1 to 10")
    if confidence not in ("low", "medium", "high"):
        errors.append("Confidence must be low, medium or high")
    if errors:
        return ParsedResult(parse_errors=errors)
    return ParsedResult(
        summary="\n".join(sections["summary"]),
        key_points=points,
        score=int(rating),
        confidence=confidence,
        reasoning="\n".join(sections["reasoning"]),
    )


# -----------------------------------------------------------------------------
# Stage: Render
# -----------------------------------------------------------------------------

def stage_render(batch_id: str) -> Path | None:
    """Stage 5: Generate final outputs from parsed results.

    Use when: producing human-readable output (HTML, reports)
    from aggregated parsed results.

    Output: {output_dir}/index.html
    Returns: Path to the rendered output file, or None if no results.
    """
    batch_dir = get_batch_dir(batch_id)
    output_dir = get_output_dir(batch_id)

    # Load aggregated results
    results_file = _file(batch_dir, "all_results.json")
    if not results_file.exists():
        print("No results to render. Run parse stage first.")
        return None

    with results_file.open(encoding="utf-8") as f:
        results: list[dict[str, Any]] = json.load(f)

    # CUSTOMIZE: Replace with your rendering logic
    html = render_html(results, batch_id)

    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = _file(output_dir, "index.html")
    _write(output_file, html)

    print(f"Rendered: {output_file}")
    return output_file


def render_html(results: list[dict[str, Any]], batch_id: str) -> str:
    """Generate HTML output from results.

    Use when: creating a summary HTML table from parsed pipeline results.
    """
    import html as html_lib

    batch_id = html_lib.escape(batch_id)
    rows = ""
    for r in results:
        if r.get("parse_errors"):
            errors = html_lib.escape(", ".join(r["parse_errors"]))
            rows += (f'<tr><td>{html_lib.escape(r["id"])}</td>'
                     f'<td colspan="3">Rejected: {errors}</td></tr>')
            continue
        rows += f"""
        <tr>
            <td>{html_lib.escape(r.get('id', ''))}</td>
            <td>{html_lib.escape(r.get('summary', '')[:100])}...</td>
            <td>{html_lib.escape(str(r.get('score', 'N/A')))}</td>
            <td>{html_lib.escape(r.get('confidence', ''))}</td>
        </tr>"""

    return f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Results - {batch_id}</title>
    <style>
        body {{ font-family: system-ui, sans-serif; max-width: 1000px; margin: 0 auto; padding: 20px; }}
        table {{ width: 100%; border-collapse: collapse; }}
        th, td {{ text-align: left; padding: 10px; border-bottom: 1px solid #ddd; }}
        th {{ background: #f5f5f5; }}
    </style>
</head>
<body>
    <h1>Results: {batch_id}</h1>
    <p>Local demo with mock responses. Scores and confidence are illustrative.</p>
    <p>{len(results)} responses inspected</p>
    <table>
        <tr>
            <th>ID</th>
            <th>Summary</th>
            <th>Score</th>
            <th>Confidence</th>
        </tr>
        {rows}
    </table>
</body>
</html>"""


# -----------------------------------------------------------------------------
# Clean Stage
# -----------------------------------------------------------------------------

def stage_clean(batch_id: str, from_stage: str | None = None) -> int:
    """Remove intermediate data and aggregate results. Leave rendered reports alone.

    Use when: a stage produced bad results and needs to be re-run,
    or when clearing all intermediate files for a fresh pipeline run.

    Returns: Number of files deleted.
    """
    stage_outputs = {
        "acquire": "raw.json",
        "prepare": "prompt.md",
        "process": "response.md",
        "parse": "parsed.json",
    }
    batch_dir = get_batch_dir(batch_id)
    start = list(stage_outputs).index(from_stage) if from_stage is not None else 0
    if not batch_dir.exists():
        print(f"No data directory for {batch_id}")
        return 0

    # Validate the entire selection before deleting the first file.
    filenames = list(stage_outputs.values())[start:]
    targets = [_file(item, name) for item in _items(batch_dir) for name in filenames]
    targets.append(_file(batch_dir, "all_results.json"))
    existing = [path for path in targets if path.exists()]
    for path in existing:
        path.unlink()
    print(f"Cleaned {len(existing)} files from stage '{from_stage or 'all'}' onwards")
    return len(existing)


# -----------------------------------------------------------------------------
# Cost Estimation
# -----------------------------------------------------------------------------

def stage_estimate(batch_id: str) -> dict[str, Any] | None:
    """Estimate processing costs before running the process stage.

    Use when: projecting token costs and budget requirements before
    committing to expensive LLM API calls.

    Returns: Dict with item_count, token estimates, and cost projection,
             or None if no prompts are available.
    """
    batch_dir = get_batch_dir(batch_id)

    if not batch_dir.exists():
        print(f"No data directory for {batch_id}. Run acquire first.")
        return None

    # Count items and estimate tokens
    item_count = 0
    total_prompt_chars = 0

    for item_dir in _items(batch_dir):
        prompt_file = _file(item_dir, "prompt.md")
        if prompt_file.exists():
            total_prompt_chars += len(prompt_file.read_text(encoding="utf-8"))
            item_count += 1

    if item_count == 0:
        print("No prompts found. Run prepare first.")
        return None

    # Rough token estimation (1 token ~ 4 chars)
    est_input_tokens = total_prompt_chars / 4
    est_output_tokens = item_count * 500  # Assume 500 tokens per response

    # Example pricing (adjust for your model)
    input_price = 3.0 / 1_000_000   # $3 per MTok
    output_price = 15.0 / 1_000_000  # $15 per MTok

    est_cost = (est_input_tokens * input_price) + (est_output_tokens * output_price)

    estimate: dict[str, Any] = {
        "batch_id": batch_id,
        "item_count": item_count,
        "est_input_tokens": int(est_input_tokens),
        "est_output_tokens": int(est_output_tokens),
        "est_cost_usd": round(est_cost, 2),
    }

    print(f"Illustrative cost for {batch_id} using hypothetical prices and token counts")
    print(f"  Items: {item_count}")
    print(f"  Estimated input tokens: {int(est_input_tokens):,}")
    print(f"  Estimated output tokens: {int(est_output_tokens):,}")
    print(f"  Estimated cost: ${est_cost:.2f}")
    print("The mock demo makes no API calls. Include retries when budgeting a real run.")

    return estimate


# -----------------------------------------------------------------------------
# CLI
# -----------------------------------------------------------------------------

def main() -> None:
    """Entry point for CLI usage. Parses arguments and dispatches to stages."""
    parser = argparse.ArgumentParser(
        description="Offline mock batch processing demo",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )

    parser.add_argument(
        "stage",
        choices=["acquire", "prepare", "process", "parse", "render", "all", "clean", "estimate"],
        help="Pipeline stage to run",
    )
    parser.add_argument(
        "--batch-id",
        default=None,
        type=_identifier,
        help="ASCII letters, digits, underscores or hyphens (default: today's date)",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Limit number of items (for testing)",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=5,
        help="Number of parallel workers for processing",
    )
    parser.add_argument(
        "--model",
        default="claude-sonnet-4-6",
        help="Placeholder model name. This demo never calls a model.",
    )
    parser.add_argument(
        "--clean-stage",
        choices=["acquire", "prepare", "process", "parse"],
        help="For clean: only clean this stage and downstream",
    )

    args = parser.parse_args()

    if args.limit is not None and args.limit < 0:
        parser.error("--limit must be nonnegative")
    if args.workers <= 0:
        parser.error("--workers must be positive")
    batch_id = args.batch_id if args.batch_id is not None else date.today().isoformat()
    print(f"Offline demo with mock responses. Batch ID: {batch_id}\n")

    if args.stage == "clean":
        stage_clean(batch_id, args.clean_stage)
    elif args.stage == "estimate":
        stage_estimate(batch_id)
    if args.stage in ("acquire", "all"):
        stage_acquire(batch_id, args.limit)
    if args.stage in ("prepare", "all"):
        stage_prepare(batch_id)
    if args.stage in ("process", "all"):
        results = stage_process(batch_id, args.model, args.workers)
        if any(error is not None for _, _, error in results):
            parser.error("mock response generation failed")
    rejected = 0
    if args.stage in ("parse", "all"):
        rows = stage_parse(batch_id)
        rejected = sum(bool(row["parse_errors"]) for row in rows)
    if args.stage in ("render", "all"):
        stage_render(batch_id)
    if rejected:
        parser.error(f"{rejected} responses rejected. Inspect parse_errors in all_results.json.")


if __name__ == "__main__":
    main()
