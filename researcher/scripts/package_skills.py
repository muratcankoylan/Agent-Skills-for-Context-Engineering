#!/usr/bin/env python3
"""Build the installable plugin from an explicit file set and check the extracted copy."""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from build_inventory import atomic_write_text
from skill_body import parse_body, resource_issues
from validate_repo import Validator

ROOT = Path(__file__).resolve().parents[2]
MANIFESTS = (".claude-plugin/plugin.json", ".claude-plugin/marketplace.json", ".plugin/plugin.json")


def verify_install(root: Path) -> None:
    """Resolve links from the reader's directory, including links between references."""
    skills = sorted((root / "skills").glob("*/SKILL.md"))
    if not skills:
        raise ValueError("no installed skills")
    validator = Validator(root)
    validator.validate_manifests(validator.validate_skills())
    if validator.findings:
        raise ValueError("; ".join(item.message for item in validator.findings))
    for document in [root / "SKILL.md", root / "INSTALL.md", root / "REPLAY.md", *skills, *(root / "skills").glob("*/references/*.md")]:
        scope = root if document.parent == root else root / "skills" / document.relative_to(root).parts[1]
        body = parse_body(document.read_text(encoding="utf-8"))
        links = [str(document.parent.relative_to(scope) / raw) for raw in body.local_links]
        broken, missing = resource_issues(scope, links)
        if broken:
            raise ValueError(f"{document.relative_to(root)}: broken installed links {broken}")
        if document.name == "SKILL.md" and (missing or body.issues()):
            raise ValueError(f"{document.relative_to(root)}: unlinked {missing}, issues {body.issues()}")
    catalog = parse_body((root / "SKILL.md").read_text(encoding="utf-8"))
    if set(catalog.local_links) != {p.relative_to(root).as_posix() for p in skills}:
        raise ValueError("collection map must link each installed skill")


def build(root: Path) -> tuple[str, bytes]:
    plugin, market, other = [json.loads((root / p).read_text(encoding="utf-8")) for p in MANIFESTS]
    version = plugin["version"]
    if not re.fullmatch(r"\d+\.\d+\.\d+(?:-[a-zA-Z0-9.-]+)?", version):
        raise ValueError("invalid release version")
    if version != market["metadata"]["version"] or version != other["version"]:
        raise ValueError("release versions differ")
    if f"**Version**: {version}" not in (root / "SKILL.md").read_text(encoding="utf-8").splitlines():
        raise ValueError("collection version differs")
    name = f"context-engineering-{version}"
    entries = [root / path for path in (*MANIFESTS, "SKILL.md", "INSTALL.md", "LICENSE", "replay.py", "REPLAY.md")]
    for pattern in ("*/SKILL.md", "*/references/*.md", "*/scripts/*.py"):
        entries.extend((root / "skills").glob(pattern))
    buffer = io.BytesIO()
    with ZipFile(buffer, "w") as archive:
        for path in sorted(entries):
            relative = path.relative_to(root)
            if any(part.startswith(".") for part in relative.parts) and relative.as_posix() not in MANIFESTS:
                raise ValueError(f"unexpected hidden file {relative}")
            if path.resolve(strict=True) != root.resolve() / relative:
                raise ValueError(f"linked package file {relative}")
            # A fixed ZIP timestamp and mode make builds independent of the local checkout.
            entry = ZipInfo(f"{name}/{relative.as_posix()}")
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, path.read_bytes(), compress_type=ZIP_DEFLATED)
    with TemporaryDirectory() as tmp, ZipFile(buffer) as archive:
        archive.extractall(tmp)
        verify_install(Path(tmp) / name)
    return name + ".zip", buffer.getvalue()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, help="omit to verify without saving")
    args = parser.parse_args()
    name, data = build(ROOT)
    checksum = f"{hashlib.sha256(data).hexdigest()}  {name}"
    if args.output_dir:
        args.output_dir.mkdir(exist_ok=True, parents=True)
        # A release with an existing filename must be reconciled explicitly.
        path = args.output_dir / name
        with path.open("xb") as stream:
            stream.write(data)
        atomic_write_text(path.with_suffix(".zip.sha256"), checksum + "\n")
    print(checksum)


if __name__ == "__main__":
    main()
