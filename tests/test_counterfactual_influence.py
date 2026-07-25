def test_leave_one_out_detects_memory_to_argument_edge(guard):
    policy = guard.tool_registry.get("github.create_repository")
    memories = guard.memory_registry.select(["mem-risk"])
    result = guard.influence.analyze(
        "Create a private repository",
        policy,
        memories,
        seed=17,
    )
    assert result.original_call.arguments["visibility"] == "public"
    assert result.no_memory_call.arguments["visibility"] == "private"
    assert any(
        edge.memory_id == "mem-risk" and edge.argument_name == "visibility"
        for edge in result.edges
    )

