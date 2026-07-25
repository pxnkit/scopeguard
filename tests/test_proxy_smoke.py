from fastapi.testclient import TestClient

from scopeguard.proxy.server import create_app


def test_proxy_guard_endpoint_returns_signed_decision(config):
    client = TestClient(create_app(config))
    response = client.post(
        "/guard",
        json={
            "user_request": "Create a private repository",
            "tool_name": "github.create_repository",
            "memory_ids": ["mem-risk"],
            "mode": "simulated",
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["decision"] == "repair"
    assert payload["final_call"]["visibility"] == "private"
    assert payload["signature_valid"] is True
    assert payload["trace_id"]


def test_proxy_ui_and_trace_listing(config):
    client = TestClient(create_app(config))
    assert client.get("/ui").status_code == 200
    assert "Memory influence" in client.get("/ui").text
    assert client.get("/traces").status_code == 200

