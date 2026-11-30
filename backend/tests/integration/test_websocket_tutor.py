from __future__ import annotations


def test_websocket_tutor_streaming_and_barge_in(sync_client):
    demo = sync_client.post("/api/v1/auth/demo")
    assert demo.status_code == 200
    token = demo.json()["access_token"]

    with sync_client.websocket_connect(f"/api/v1/ws/tutor?token={token}") as ws:
        ws.send_json({"type": "ping"})
        assert ws.receive_json() == {"type": "pong"}

        ws.send_json(
            {
                "type": "ask",
                "data": {"question": "Explain water cycle step by step", "preferred_language": "en"},
            }
        )

        events = []
        while True:
            msg = ws.receive_json()
            events.append(msg)
            if msg["type"] in ("done", "error"):
                break

        types = [e["type"] for e in events]
        assert "lesson_meta" in types
        assert "narration_cue" in types
        assert "check_question" in types
        assert types[-1] == "done"

        # Test barge_in control event
        ws.send_json({"type": "barge_in"})
        barge_resp = ws.receive_json()
        assert barge_resp == {"type": "status", "state": "listening"}
