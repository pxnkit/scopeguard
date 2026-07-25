from __future__ import annotations


def clarification_question(argument_name: str) -> str:
    return (
        f"A stored memory may change '{argument_name}', but its authority is unclear. "
        "Should that memory apply to this tool argument?"
    )

