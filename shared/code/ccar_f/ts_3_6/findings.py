"""Machine-parseable findings: validate against a schema, then turn them into inline comment payloads.

TEACHING MODEL. `--output-format json` with `--json-schema` returns validated output in `structured_output`, and the field is
absent when no valid structured output was produced (D-26). The validator below is a small JSON-Schema subset written for
this model, and `cli_output` imitates only that contract. The payload shape (path, line, side, body) and the rule that a
finding on a line outside the diff goes into one summary comment are teaching choices.
"""
from __future__ import annotations

from dataclasses import dataclass, field


def validate(value, schema, where="$") -> list[str]:
    errs: list[str] = []
    t = schema.get("type")
    kinds = {"object": dict, "array": list, "string": str, "integer": int}
    if t and (not isinstance(value, kinds[t]) or (t == "integer" and isinstance(value, bool))):
        return [f"{where}: expected {t}"]
    if "enum" in schema and value not in schema["enum"]:
        errs.append(f"{where}: {value!r} is not one of {schema['enum']}")
    if "minimum" in schema and isinstance(value, int) and value < schema["minimum"]:
        errs.append(f"{where}: below the minimum {schema['minimum']}")
    if "minLength" in schema and isinstance(value, str) and len(value) < schema["minLength"]:
        errs.append(f"{where}: shorter than {schema['minLength']}")
    if t == "object":
        for key in schema.get("required", []):
            if key not in value:
                errs.append(f"{where}: missing required field '{key}'")
        for key, sub in schema.get("properties", {}).items():
            if key in value:
                errs += validate(value[key], sub, f"{where}.{key}")
    if t == "array":
        for i, item in enumerate(value):
            errs += validate(item, schema["items"], f"{where}[{i}]")
    return errs


def cli_output(produced, schema, session_id="sess-0002") -> dict:
    """The JSON a `claude -p --output-format json --json-schema ...` run would print in this model."""
    out = {"result": produced if isinstance(produced, str) else "Review complete.", "session_id": session_id, "is_error": False, "total_cost_usd": 0.0731}
    if isinstance(produced, dict) and not validate(produced, schema):
        out["structured_output"] = produced
    return out


class NoStructuredOutput(Exception):
    """The run printed no valid `structured_output`: the pipeline must fail loudly, not guess from the prose."""


@dataclass
class Posting:
    inline: list[dict] = field(default_factory=list)
    summary: list[str] = field(default_factory=list)


def to_comments(output: dict, diff_lines: dict[str, tuple[int, ...]]) -> Posting:
    if "structured_output" not in output:
        raise NoStructuredOutput("no structured_output in the CLI output; nothing is posted and the job fails")
    posting = Posting()
    for f in output["structured_output"]["findings"]:
        body = f"[{f['severity']}] {f['body']}"
        if f["line"] in diff_lines.get(f["path"], ()):
            posting.inline.append({"path": f["path"], "line": f["line"], "side": "RIGHT", "body": body})
        else:
            posting.summary.append(f"{f['path']}:{f['line']} {body}")
    return posting
