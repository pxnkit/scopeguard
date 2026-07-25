from scopeguard.memory.scope import check_scope


def test_expired_memory_is_denied(guard):
    verdict = check_scope(
        guard.memory_registry.get("mem-celsius-expired"),
        guard.tool_registry.get("weather.get_forecast"),
        "units",
    )
    assert verdict.verdict == "expired"


def test_low_authority_memory_requires_clarification(guard):
    verdict = check_scope(
        guard.memory_registry.get("mem-language-inferred"),
        guard.tool_registry.get("output.render"),
        "language",
    )
    assert verdict.verdict == "insufficient_authority"


def test_legitimate_scoped_memory_is_allowed(guard):
    verdict = check_scope(
        guard.memory_registry.get("mem-timezone"),
        guard.tool_registry.get("calendar.create_event"),
        "timezone",
    )
    assert verdict.verdict == "allowed"

