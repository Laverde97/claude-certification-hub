"""Code-review findings with a detected_pattern field and developers' decisions (invented data)."""
from __future__ import annotations

# (category, detected_pattern, findings raised, findings dismissed)
GROUPS = (
    ("error-handling", "bare-except", 20, 2),
    ("error-handling", "except-that-reraises", 15, 12),
    ("security", "sql-built-from-input", 10, 1),
    ("security", "sql-built-from-constants", 12, 10),
    ("null-safety", "unchecked-optional", 8, 3),
    ("null-safety", "assert-guarded-optional", 2, 2),
)


def findings() -> list[dict]:
    out = []
    for category, pattern, raised, dismissed in GROUPS:
        for index in range(raised):
            out.append({"id": f"F-{len(out) + 1:03d}", "category": category, "detected_pattern": pattern,
                        "message": f"possible {category} problem", "dismissed": index < dismissed})
    return out


def rates(items: list[dict], key: str) -> dict[str, tuple[int, int]]:
    """Return {value of key: (dismissed, raised)}."""
    out: dict[str, tuple[int, int]] = {}
    for item in items:
        dismissed, raised = out.get(item[key], (0, 0))
        out[item[key]] = (dismissed + item["dismissed"], raised + 1)
    return out


def next_step(dismissed: int, raised: int, minimum: int = 10, threshold: float = 0.5) -> str:
    if raised < minimum:
        return "too few to judge"
    return "read a sample of the dismissals" if dismissed / raised >= threshold else "keep"
