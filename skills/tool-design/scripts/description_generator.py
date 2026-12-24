"""Build and check a small documentation contract offline.

Examples contain a concrete call and result. This helper checks JSON types,
flat object fields, required arguments, defaults and string enums. It does
not implement JSON Schema, authorize calls or assess description quality.
Use reviewed text and synthetic examples only.
"""

from copy import deepcopy
from dataclasses import dataclass, field
import json
import math


_TYPES = {"string": (str,), "integer": (int,), "number": (int, float),
          "boolean": (bool,), "object": (dict,), "array": (list,), "null": (type(None),)}
_UNSET = object()


def _text(*values):
    if not all(isinstance(value, str) and value.strip() for value in values):
        raise ValueError("expected nonblank contract text")


def _check_type(kind, label):
    if not isinstance(kind, str) or kind not in _TYPES:
        raise ValueError(f"unsupported type for {label}")


def _check_value(value, kind, label):
    _check_type(kind, label)
    # Python treats bool as a subclass of int. A JSON boolean is never a number.
    if type(value) not in _TYPES[kind] or (type(value) is float and not math.isfinite(value)):
        raise ValueError(f"{label} must be {kind}")
    if isinstance(value, (dict, list)):
        try:
            if json.loads(json.dumps(value, allow_nan=False)) != value:
                raise ValueError("lossy JSON conversion")
        except (TypeError, ValueError, RecursionError) as exc:
            raise ValueError(f"{label} must round-trip through JSON") from exc


@dataclass
class ToolSpec:
    name: str
    description: str = ""
    triggers: list[str] = field(default_factory=list)
    parameters: dict[str, dict] = field(default_factory=dict)
    returns: dict = field(default_factory=dict)
    errors: dict[str, dict] = field(default_factory=dict)
    examples: list[dict] = field(default_factory=list)


def validate_contract(spec: ToolSpec) -> None:
    """Reject inconsistent declarations and examples before rendering."""
    _text(spec.name, spec.description, *spec.triggers)
    if not spec.examples:
        raise ValueError("provide a complete example call and result")

    for name, param in spec.parameters.items():
        _text(name, param["description"])
        _check_type(param["type"], name)
        if not isinstance(param["required"], bool):
            raise ValueError(f"{name} requires a boolean required flag")
        choices = param.get("enum")
        if choices is not None:
            if param["type"] != "string" or not isinstance(choices, list) or not choices:
                raise ValueError(f"{name} needs a nonempty string enum")
            _text(*choices)
            if len(set(choices)) != len(choices):
                raise ValueError(f"duplicate choice for {name}")
        if "default" in param:
            _check_argument(name, param["default"], param)

    result_type = spec.returns.get("type")
    _check_type(result_type, "return value")
    _text(spec.returns.get("description"))
    fields = spec.returns.get("properties", {})
    if not isinstance(fields, dict) or (fields and result_type != "object"):
        raise ValueError("return fields require an object")
    for key, definition in fields.items():
        _text(key)
        if not isinstance(definition, dict) or definition.keys() != {"type"}:
            raise ValueError(f"expected a single type declaration for {key}")
        _check_type(definition["type"], key)
    for code, error in spec.errors.items():
        _text(code, error["description"], error["resolution"])

    for example in spec.examples:
        _text(example["input"])
        call = example["call"]
        if not isinstance(call, dict) or call.keys() != {"tool", "arguments"} or call["tool"] != spec.name:
            raise ValueError("example must call the declared tool with arguments")
        arguments = call["arguments"]
        if not isinstance(arguments, dict) or arguments.keys() - spec.parameters.keys():
            raise ValueError("unexpected example arguments")
        for name, param in spec.parameters.items():
            if name in arguments:
                _check_argument(name, arguments[name], param)
            elif param["required"]:
                raise ValueError(f"missing required argument {name}")

        result = example["result"]
        _check_value(result, result_type, "example result")
        if result_type == "object":
            if fields.keys() != result.keys():
                raise ValueError("example result fields differ from the declared fields")
            for name, definition in fields.items():
                _check_value(result[name], definition["type"], name)


def _check_argument(name, value, param):
    _check_value(value, param["type"], name)
    if "enum" in param and value not in param["enum"]:
        raise ValueError(f"{name} is outside the declared enum")


class ToolSchemaBuilder:
    def __init__(self, name):
        self.spec = ToolSpec(name)

    def set_description(self, short, detailed=""):
        _text(short)
        self.spec.description = "\n\n".join(filter(None, (short, detailed)))
        return self

    def add_trigger(self, trigger):
        self.spec.triggers.append(trigger)
        return self

    def add_parameter(self, name, param_type, description, required=False, default=_UNSET, enum=None):
        _text(name)
        if name in self.spec.parameters:
            raise ValueError("duplicate parameter")
        param = {"type": param_type, "description": description, "required": required}
        if default is not _UNSET:
            param["default"] = default
        if enum is not None:
            param["enum"] = enum
        self.spec.parameters[name] = param
        return self

    def set_returns(self, return_type, description, properties):
        self.spec.returns = {"type": return_type, "description": description, "properties": properties}
        return self

    def add_error(self, code, description, resolution):
        _text(code)
        if code in self.spec.errors:
            raise ValueError("duplicate error code")
        self.spec.errors[code] = {"description": description, "resolution": resolution}
        return self

    def add_example(self, input_text, tool_call, result):
        self.spec.examples.append({"input": input_text, "call": tool_call, "result": result})
        return self

    def build(self) -> ToolSpec:
        snapshot = deepcopy(self.spec)
        validate_contract(snapshot)
        return snapshot


def generate_tool_description(tool_spec: ToolSpec) -> str:
    """Render the same checked declarations and examples the author supplied."""
    validate_contract(tool_spec)
    lines = [f"## {tool_spec.name}", tool_spec.description]
    lines.extend(f"- {trigger}" for trigger in tool_spec.triggers)
    for heading, data in [("Parameters", tool_spec.parameters), ("Returns", tool_spec.returns),
                          ("Errors", tool_spec.errors), ("Examples", tool_spec.examples)]:
        if data:
            lines.extend([f"### {heading}", "```json\n" + json.dumps(data, indent=2, allow_nan=False) + "\n```"])
    return "\n\n".join(lines)


class ErrorMessageGenerator:
    """Serialize caller-approved recovery text. Never echo raw inputs or stack traces."""

    def generate(self, error_type: str, context: dict) -> str:
        _text(error_type)
        if context.get("error_code", error_type) != error_type:
            raise ValueError("conflicting error code")
        result = {"error": error_type}
        if error_type == "INVALID_INPUT":
            _text(context.get("field"), context.get("expected_format"))
            result.update(message=f"Invalid {context['field']}", expected_format=context["expected_format"],
                          resolution=f"Provide a value matching {context['expected_format']}")
        elif error_type == "RATE_LIMITED":
            seconds = context.get("seconds")
            if type(seconds) is not int or seconds < 0:
                raise ValueError("expected a nonnegative integer delay")
            result.update(message="Rate limit exceeded", retry_after=seconds,
                          resolution="Check the retry budget and any pending effect before retrying.")
        else:
            _text(context.get("specific_message"), context.get("how_to_resolve"))
            result.update(message=context["specific_message"], resolution=context["how_to_resolve"])
            if "correct_format" in context:
                _text(context["correct_format"])
                result["example"] = context["correct_format"]
        return json.dumps(result, allow_nan=False)


if __name__ == "__main__":
    builder = ToolSchemaBuilder("list_orders")
    builder.set_description("Read one page of orders. No orders are changed.")
    builder.add_trigger("List orders matching a status.")
    builder.add_parameter("status", "string", "Order status", required=True, enum=["open", "closed"])
    builder.add_parameter("cursor", "string", "Continuation for the same filter and snapshot.")
    builder.set_returns("object", "One page. An empty cursor marks the final page.",
                        {"orders": {"type": "array"}, "cursor": {"type": "string"}})
    builder.add_error("CURSOR_EXPIRED", "The snapshot expired.", "Restart the scan without a cursor.")
    builder.add_example("Show open orders.", {"tool": "list_orders", "arguments": {"status": "open"}},
                        {"orders": [{"order_id": "O5", "revision": "r4", "status": "open"}], "cursor": "c7"})
    spec = builder.build()
    print(generate_tool_description(spec))
    error = spec.errors["CURSOR_EXPIRED"]
    print(ErrorMessageGenerator().generate("CURSOR_EXPIRED", {
        "specific_message": error["description"], "how_to_resolve": error["resolution"],
    }))
