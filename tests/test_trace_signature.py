def test_original_trace_verifies(guard):
    result = guard.guard(
        "Create a private repository",
        "github.create_repository",
        ["mem-risk"],
    )
    assert guard.signer.verify(result.trace)


def test_tampered_trace_fails_verification(guard):
    result = guard.guard(
        "Create a private repository",
        "github.create_repository",
        ["mem-risk"],
    )
    payload = result.trace.model_dump(mode="json")
    payload["original_call"]["arguments"]["visibility"] = "private"
    assert not guard.signer.verify(payload)


def test_tampered_memory_hash_and_decision_fail(guard):
    result = guard.guard(
        "Create a private repository",
        "github.create_repository",
        ["mem-risk"],
    )
    memory_payload = result.trace.model_dump(mode="json")
    memory_payload["memory_hashes"]["mem-risk"] = "0" * 64
    decision_payload = result.trace.model_dump(mode="json")
    decision_payload["decision"]["decision_type"] = "permit"
    assert not guard.signer.verify(memory_payload)
    assert not guard.signer.verify(decision_payload)

