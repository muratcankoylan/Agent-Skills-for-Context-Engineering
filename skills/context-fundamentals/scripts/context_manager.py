"""Offline teaching aid for inspecting which text fits a rough context budget.

The estimates use four characters per token. Production enforcement needs the
actual serialized request, provider tokenizer, tool protocol and output reserve.
A concatenated text preview cannot preserve message roles or confer authority.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

_CHARACTERS_PER_TOKEN = 4


def estimate_token_count(text: str) -> int:
    """Rough English prose estimate, rounded up for short sections."""
    return (len(text) + _CHARACTERS_PER_TOKEN - 1) // _CHARACTERS_PER_TOKEN


def _message_size(message: dict[str, Any]) -> int:
    # Count the visible fields, including tool arguments, in a sample encoding.
    return estimate_token_count(json.dumps(message, ensure_ascii=False, separators=(",", ":")))


def estimate_message_tokens(messages: list[dict[str, Any]]) -> int:
    """Sum estimates for individually serialized messages."""
    return sum(_message_size(message) for message in messages)


def count_tokens_by_type(context: dict[str, Any]) -> dict[str, int]:
    """Estimate sizes of the supplied components, counting each message once.

    Use one representation of each component. In particular, avoid supplying
    the same result both as a tool message and in a separate tool_outputs list.
    """
    counts = dict.fromkeys(
        ("system_prompt", "tool_definitions", "retrieved_documents",
         "message_history", "tool_outputs", "other"), 0
    )
    for field, value in context.items():
        if field == "messages":
            for message in value:
                category = {"tool": "tool_outputs", "system": "system_prompt"}.get(
                    message["role"], "message_history"
                )
                counts[category] += _message_size(message)
        elif field in {"tools", "documents", "tool_outputs"}:
            category = {"tools": "tool_definitions", "documents": "retrieved_documents",
                        "tool_outputs": "tool_outputs"}[field]
            counts[category] += sum(estimate_token_count(str(item)) for item in value)
        else:
            counts["system_prompt" if field == "system" else "other"] += estimate_token_count(str(value))
    return counts


class ContextBuilder:
    """Keep system and task text, then select whole optional sections by priority."""

    def __init__(self, context_limit: int = 100_000) -> None:
        self.context_limit = context_limit
        self.sections: dict[str, dict[str, Any]] = {}
        self._report: dict[str, Any] | None = None

    def add_section(
        self, name: str, content: str, priority: int = 0, category: str = "other",
        *, required: bool = False,
    ) -> None:
        """Add a section. Mark any other indispensable text as required."""
        if not isinstance(content, str):
            raise TypeError("section content must be text")
        self._report = None
        self.sections[name] = {
            "content": content,
            "priority": priority,
            "required": required or name in {"system", "task"} or category in {"system", "task"},
        }

    def build(self, max_tokens: int | None = None) -> str:
        """Assemble a preview or fail if mandatory sections cannot fit."""
        self._report = None
        limit = self.context_limit if max_tokens is None else max_tokens
        if limit <= 0:
            raise ValueError("context limit must be positive")
        order = sorted(
            self.sections, key=lambda name: (self.sections[name]["required"],
                                             self.sections[name]["priority"]), reverse=True,
        )
        included, omitted = {}, []
        size = 0
        for name in order:
            section = self.sections[name]
            content = section["content"]
            next_size = size + (2 if included else 0) + len(content)
            if not content.strip() or next_size > limit * _CHARACTERS_PER_TOKEN:
                if section["required"]:
                    raise ValueError(f"required section {name!r} is empty or exceeds the available budget")
                omitted.append(name)
                continue
            included[name] = content
            size = next_size

        preview = "\n\n".join(included.values())
        self._report = {
            "estimate": "four characters per token, total includes separators",
            "total_tokens": estimate_token_count(preview),
            "limit": limit,
            "by_section": {name: estimate_token_count(text) for name, text in included.items()},
            "omitted": omitted,
        }
        return preview

    def get_usage_report(self) -> dict[str, Any]:
        """Report the last assembled preview. Section estimates round separately."""
        if self._report is None:
            self.build()
        return self._report


def truncate_context(context: str, max_tokens: int, preserve_start: bool = True) -> str:
    """Clip plain text by the demo character estimate, preserving whitespace."""
    if max_tokens < 0:
        raise ValueError("negative budget")
    size = max_tokens * _CHARACTERS_PER_TOKEN
    return context[:size] if preserve_start or not size else context[-size:]


def truncate_messages(messages: list[dict[str, Any]], max_tokens: int) -> list[dict[str, Any]]:
    """Trim plain chat text only. Keep instructions, user turns, summaries and the latest turn.

    Refuse to compact structured tool exchanges without protocol-aware grouping.
    """
    if max_tokens < 0:
        raise ValueError("negative budget")
    if estimate_message_tokens(messages) <= max_tokens:
        return messages.copy()
    if any(
        message.get("role") not in {"user", "assistant", "system", "developer"}
        or set(message) - {"role", "content", "is_summary"}
        or not isinstance(message.get("content"), str)
        for message in messages
    ):
        raise ValueError("structured messages require protocol-aware compaction")

    keep = {i for i, m in enumerate(messages)
            if m["role"] != "assistant" or m.get("is_summary") or i == len(messages) - 1}
    remaining = max_tokens - sum(_message_size(messages[i]) for i in keep)
    if remaining < 0:
        raise ValueError("required messages exceed the available budget")
    for i in reversed(range(len(messages))):
        if i not in keep:
            size = _message_size(messages[i])
            if size > remaining:
                break
            keep.add(i)
            remaining -= size
    return [messages[i] for i in sorted(keep)]


def validate_context_structure(context: dict[str, Any]) -> dict[str, Any]:
    """Check mandatory text fields in assembled sections, independent of model limits."""
    issues = [f"missing or empty {name}" for name in ("system", "task")
              if not isinstance(context.get(name), str) or not context[name].strip()]
    return {"valid": not issues, "issues": issues}


class ProgressiveDisclosureManager:
    """Read relative paths in a trusted local snapshot. Use force for a fresh read."""

    def __init__(self, base_dir: str = ".") -> None:
        self.base_dir = Path(base_dir).resolve()
        self.loaded_files: dict[Path, str] = {}

    def load_summary(self, summary_path: str) -> str:
        return self.load_detail(summary_path)

    def load_detail(self, detail_path: str, force: bool = False) -> str:
        path = (self.base_dir / detail_path).resolve(strict=True)
        if not path.is_relative_to(self.base_dir):
            raise ValueError("reference outside the snapshot")
        if force or path not in self.loaded_files:
            self.loaded_files[path] = path.read_text(encoding="utf-8")
        return self.loaded_files[path]

    def get_contextual_info(self, reference: dict[str, Any]) -> str:
        key = "detail_path" if reference.get("need_detail") else "summary_path"
        return self.load_detail(reference[key])


def build_agent_context(
    task: str, system_prompt: str, documents: list[str] | None = None, context_limit: int = 80_000,
) -> dict[str, Any]:
    """Preview retained sections. A missing mandatory section raises ValueError."""
    builder = ContextBuilder(context_limit)
    builder.add_section("system", system_prompt, priority=10)
    builder.add_section("task", task, priority=9)
    for index, document in enumerate(documents or []):
        builder.add_section(f"document_{index}", document)
    preview = builder.build()
    report = builder.get_usage_report()
    selected = {name: builder.sections[name]["content"] for name in report["by_section"]}
    return {
        "context": preview,
        "usage_report": report,
        "validation": validate_context_structure(selected),
    }


if __name__ == "__main__":
    sample = build_agent_context(
        task="Check order.id compatibility.",
        system_prompt="Review the released and candidate schemas.",
        documents=["Released order.id is text.", "Candidate order.id is numeric.", "unrelated " * 40],
        context_limit=50,
    )
    print(json.dumps(sample["usage_report"], indent=2))
