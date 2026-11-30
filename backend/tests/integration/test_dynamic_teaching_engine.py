from __future__ import annotations

import pytest


@pytest.mark.asyncio
async def test_dynamic_ai_teacher_handles_all_unseen_questions(client):
    demo = await client.post("/api/v1/auth/demo")
    assert demo.status_code == 200
    headers = {"Authorization": f"Bearer {demo.json()['access_token']}"}

    test_cases = [
        ("Why does the Moon change its shape?", "threejs_scene", "moon"),
        ("How does electricity reach our homes?", "dynamic_scene", "electric"),
        ("Why do objects fall towards Earth?", "threejs_scene", "gravity"),
        ("Explain equivalent fractions", "math_dynamic", "equivalent"),
        ("How does blood circulate in the human body?", "dynamic_scene", "heart"),
        ("Why does a rainbow form?", "dynamic_scene", "rainbow"),
        ("How does a lever work?", "dynamic_scene", "lever"),
        ("Explain the difference between mass and weight", "comparative_board", "mass"),
    ]

    for question, expected_comp, expected_slug_substr in test_cases:
        resp = await client.post("/api/v1/teach/ask", headers=headers, json={"question": question})
        assert resp.status_code == 200, f"Failed for {question}: {resp.text}"
        data = resp.json()
        assert data["topic_slug"] != "photosynthesis", f"Mistakenly fell back to photosynthesis for {question}"
        assert expected_slug_substr in data["topic_slug"]
        assert data["visual_plan"]["component"] == expected_comp
        assert len(data["visual_plan"]["steps"]) >= 2
        assert data["check_question"]
        assert data["question_analysis"] is not None
        assert data["question_analysis"]["is_predefined_topic"] is False


@pytest.mark.asyncio
async def test_dynamic_hindi_heart_algebra_graph_and_confusion_reframe(client):
    demo = await client.post("/api/v1/auth/demo")
    headers = {"Authorization": f"Bearer {demo.json()['access_token']}"}

    # 1. Hindi request for Human Heart
    heart = await client.post(
        "/api/v1/teach/ask",
        headers=headers,
        json={"question": "Explain how the human heart works in Hindi."},
    )
    assert heart.status_code == 200
    h_data = heart.json()
    assert h_data["detected_language"] == "hi"
    assert h_data["question_analysis"]["subject"] == "Biology"
    assert h_data["visual_plan"]["component"] == "dynamic_scene"
    assert len(h_data["visual_plan"]["scene_spec"]["actors"]) >= 4
    session_id = h_data["session_id"]

    # 2. Student says "I don't understand" -> adapts strategy and changes visual approach
    confused = await client.post(
        "/api/v1/teach/ask",
        headers=headers,
        json={"question": "I don't understand", "session_id": session_id},
    )
    assert confused.status_code == 200
    c_data = confused.json()
    assert c_data["difficulty_level"] == "foundation"
    assert c_data["tutor_strategy"] == "analogy_simplified"
    assert c_data["visual_plan"]["component"] == "comparative_board"

    # 3. Dynamic SymPy linear algebra solver
    alg = await client.post(
        "/api/v1/teach/ask",
        headers=headers,
        json={"question": "Solve 3x + 4 = 19 step by step"},
    )
    assert alg.status_code == 200
    a_data = alg.json()
    assert a_data["visual_plan"]["component"] == "math_dynamic"
    assert a_data["visual_plan"]["props"]["solution"] == "5"

    # 4. Dynamic D3 linear graph plotter
    graph = await client.post(
        "/api/v1/teach/ask",
        headers=headers,
        json={"question": "Plot a graph for y = 2x + 1"},
    )
    assert graph.status_code == 200
    g_data = graph.json()
    assert g_data["visual_plan"]["renderer"] == "d3_svg"
    assert g_data["visual_plan"]["visual_type"] == "interactive_graph"

    # 5. Dynamic open-ended unforeseen topic fallback (History/Volcano) -> labelled_illustration / timeline
    volcano = await client.post(
        "/api/v1/teach/ask",
        headers=headers,
        json={"question": "Why do volcanoes erupt?"},
    )
    assert volcano.status_code == 200
    v_data = volcano.json()
    assert v_data["topic_slug"] != "photosynthesis"
    assert v_data["visual_plan"]["component"] in ("labelled_illustration", "timeline_map", "dynamic_scene")

    # 6. Dynamic answer evaluation on dynamic topic
    ev = await client.post(
        "/api/v1/teach/evaluate",
        headers=headers,
        json={
            "session_id": session_id,
            "question_asked": h_data["check_question"],
            "student_answer": "Lungs give fresh oxygen to blood",
            "topic_slug": h_data["topic_slug"],
            "expected_concepts": h_data["expected_concepts"],
        },
    )
    assert ev.status_code == 200
    assert ev.json()["understanding_score"] > 0

    # 7. Speech prosody beats generated cleanly
    tts = await client.post(
        "/api/v1/voice/synthesize",
        headers=headers,
        json={"text": "CO2 leaves and O2 enters! Now see how 1/2 = 2/4 works.", "language": "en"},
    )
    assert tts.status_code == 200
    assert "carbon dioxide" in tts.json()["natural_text"]
    assert len(tts.json()["beats"]) >= 2


@pytest.mark.asyncio
async def test_five_essential_qa_questions_and_tts_error_handling(client, monkeypatch):
    demo = await client.post("/api/v1/auth/demo")
    assert demo.status_code == 200
    headers = {"Authorization": f"Bearer {demo.json()['access_token']}"}

    qa_cases = [
        ("How does photosynthesis work?", "photosynthesis", "photosynthesis"),
        ("How does the human heart pump blood?", "human-heart-circulation", "dynamic_scene"),
        ("How does a rocket launch?", "rocket-launch-newton", "dynamic_scene"),
        ("Explain the water cycle.", "water-cycle", "water_cycle"),
        ("How does electricity flow in a circuit?", "electric-circuit", "electric_circuit"),
    ]

    for question, expected_slug, expected_component in qa_cases:
        resp = await client.post("/api/v1/teach/ask", headers=headers, json={"question": question})
        assert resp.status_code == 200, f"Failed on '{question}': {resp.text}"
        body = resp.json()
        assert body["topic_slug"] == expected_slug
        assert body["visual_plan"]["component"] == expected_component
        assert len(body["visual_plan"]["steps"]) >= 3
        assert body["check_question"]

    # Evaluate rocket launch answer & generate rocket quiz
    rocket_ask = await client.post("/api/v1/teach/ask", headers=headers, json={"question": "How does a rocket launch?"})
    r_data = rocket_ask.json()
    rocket_eval = await client.post(
        "/api/v1/teach/evaluate",
        headers=headers,
        json={
            "session_id": r_data["session_id"],
            "question_asked": r_data["check_question"],
            "student_answer": "Thrust pushes the rocket up to overcome Earth gravity",
            "topic_slug": "rocket-launch-newton",
            "expected_concepts": r_data["expected_concepts"],
        },
    )
    assert rocket_eval.status_code == 200
    assert rocket_eval.json()["understanding_score"] >= 0.5

    rocket_quiz = await client.post(
        "/api/v1/quiz/generate",
        headers=headers,
        json={"subject": "Physics", "topic_slug": "rocket-launch-newton", "class_level": 7, "language": "en", "num_questions": 2},
    )
    assert rocket_quiz.status_code == 200
    assert len(rocket_quiz.json()["questions"]) == 2

    # Verify ElevenLabs 401/402 handling in auto mode (graceful fallback) vs forced elevenlabs (HTTP 401/402)
    import httpx
    from app.core.config import get_settings

    class Mock402Client:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

        async def post(self, url, **kwargs):
            req = httpx.Request("POST", url)
            return httpx.Response(
                402,
                json={"detail": {"status": "payment_required", "code": "paid_plan_required", "message": "Voice requires paid plan"}},
                request=req,
            )

    monkeypatch.setenv("ELEVENLABS_API_KEY", "sk-test-invalid-or-restricted")
    monkeypatch.setenv("TTS_PROVIDER", "auto")
    get_settings.cache_clear()
    monkeypatch.setattr("app.providers.tts_provider.httpx.AsyncClient", Mock402Client)

    auto_tts = await client.post(
        "/api/v1/voice/synthesize",
        headers=headers,
        json={"text": "Testing fallback on 402", "language": "en"},
    )
    assert auto_tts.status_code == 200
    assert auto_tts.json()["use_browser_tts"] is True
    assert auto_tts.json()["provider"] == "browser_speech_synthesis"
    assert "402" in (auto_tts.json().get("warning") or "")

    monkeypatch.setenv("TTS_PROVIDER", "elevenlabs")
    get_settings.cache_clear()
    forced_tts = await client.post(
        "/api/v1/voice/synthesize",
        headers=headers,
        json={"text": "Testing explicit 402", "language": "en"},
    )
    assert forced_tts.status_code == 402
    assert "402" in forced_tts.json()["error"]["message"]
    get_settings.cache_clear()
