#!/usr/bin/env python3
"""Check the archived source bytes and the two primary links used by the skill."""

from hashlib import sha256
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
REFERENCE = LAB.parents[1] / "skills/long-horizon-prompting/references/cdc-prompt-annotated.md"
SOURCE = "https://cdn.openai.com/pdf/04d1d1e4-bc75-476a-97cf-49055cd98d31/"
DIGESTS = {
    "cdc_prompt.pdf": "0e48deee28caba82ee5b4191d4c5c6ec4d62e5d27890fa7f0d2c8868f8b758f3",
    "cdc_proof.pdf": "b4797f5053d9067329b3dcfcbf913f8bb40d13467453b1300f6d78d08460fc13",
    "cdc_prompt.txt": "113382882feb270f37489bc5a303f597701f17fde98ac83579e7a0006e1bf2ab",
    "cdc_proof.txt": "376478113e71f9e3f8a090e7b3c4a7ea06cc649939a1f5010b81b5f7e33576c6",
}


def verify(report: Path, reference: Path) -> list[str]:
    errors = []
    notes = reference.read_text(encoding="utf-8")
    for name, expected in DIGESTS.items():
        source = report / name
        if not source.is_file() or sha256(source.read_bytes()).hexdigest() != expected:
            errors.append(f"{name} missing or changed since the archived extraction")
        if name.endswith(".pdf") and f"]({SOURCE}{name})" not in notes:
            errors.append(f"missing primary link to {name} in {reference.name}")
    return errors


if __name__ == "__main__":
    problems = verify(LAB / "report", REFERENCE)
    if problems:
        raise SystemExit("\n".join(problems))
    print("Verified two PDF files, two archived text files and both source links.")
