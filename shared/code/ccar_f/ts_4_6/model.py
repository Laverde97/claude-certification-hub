"""What goes into a review request. Nothing is sent anywhere.

The change under review is invented: a parking service in which Claude has just written
the code that charges a driver. The author's note holds an unchecked belief.
"""
from __future__ import annotations

REQUIREMENT = "A stay is charged per started hour. The first 15 minutes are free."
CODE = "def charge(minutes, hourly):\n    return (minutes // 60) * hourly"
AUTHOR_NOTE = "Stays are always whole hours, because the barrier rounds them."
GENERATION_TURNS = [
    {"role": "user", "content": "Write charge(). " + REQUIREMENT},
    {"role": "assistant", "content": AUTHOR_NOTE + "\n" + CODE},
]
TASK = ("Review this code against the requirement. Report defects with the line "
        "and an input that shows each one.")


def self_review() -> list[dict]:
    """The authoring conversation is asked to look again."""
    return GENERATION_TURNS + [{"role": "user", "content": "Now review your code critically."}]


def handoff_with_rationale() -> list[dict]:
    """A new conversation, but the author's explanation travels with the code."""
    return [{"role": "user", "content": f"{TASK}\nRequirement: {REQUIREMENT}\n"
                                        f"Author's explanation: {AUTHOR_NOTE}\n{CODE}"}]


def independent_review() -> list[dict]:
    """A new conversation with the task, the requirement and the code."""
    return [{"role": "user", "content": f"{TASK}\nRequirement: {REQUIREMENT}\n{CODE}"}]


def inspect(messages: list[dict]) -> dict:
    """What a request carries. A check of its contents, not a prediction of what a model finds."""
    text = "\n".join(m["content"] for m in messages)
    return {"messages": len(messages),
            "author_reasoning": AUTHOR_NOTE in text,
            "requirement": REQUIREMENT in text,
            "code": CODE in text}
