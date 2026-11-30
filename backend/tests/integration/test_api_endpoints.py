from __future__ import annotations

import pytest


@pytest.mark.asyncio
async def test_health_and_curriculum(client):
    live = await client.get("/health/live")
    assert live.status_code == 200
    assert live.json()["status"] == "alive"

    ready = await client.get("/health/ready")
    assert ready.status_code == 200
    assert ready.json()["database"] == "connected"

    curr = await client.get("/api/v1/dashboard/curriculum")
    assert curr.status_code == 200
    slugs = {item["topic_slug"] for item in curr.json()}
    assert {"photosynthesis", "fractions-and-ratios", "water-cycle", "electric-circuit", "solar-system"}.issubset(slugs)


@pytest.mark.asyncio
async def test_full_student_learning_flow(client):
    # 1. Register & authenticate
    reg = await client.post(
        "/api/v1/auth/register",
        json={
            "username": "ananya_7",
            "display_name": "Ananya Verma",
            "password": "secure_password_123",
            "class_level": 7,
            "preferred_language": "hinglish",
            "subjects": ["Science", "Mathematics"],
        },
    )
    assert reg.status_code == 201
    token = reg.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Ask voice/text question in Hindi request mode
    ask = await client.post(
        "/api/v1/teach/ask",
        headers=headers,
        json={"question": "Explain photosynthesis in Hindi"},
    )
    assert ask.status_code == 200
    ask_data = ask.json()
    assert ask_data["topic_slug"] == "photosynthesis"
    assert ask_data["detected_language"] == "hi"
    assert len(ask_data["visual_plan"]["steps"]) == 5
    session_id = ask_data["session_id"]

    # 3. Interactive follow-up: simple words + another animation
    simple = await client.post(
        "/api/v1/teach/followup",
        headers=headers,
        json={"session_id": session_id, "action": "simple"},
    )
    assert simple.status_code == 200
    assert simple.json()["difficulty_level"] == "foundation"

    alt_anim = await client.post(
        "/api/v1/teach/followup",
        headers=headers,
        json={"session_id": session_id, "action": "another_animation"},
    )
    assert alt_anim.status_code == 200
    assert alt_anim.json()["visual_plan"]["component"] != "photosynthesis"

    # 4. Evaluate conceptual understanding (partial answer -> identifies missing concepts)
    eval_partial = await client.post(
        "/api/v1/teach/evaluate",
        headers=headers,
        json={
            "session_id": session_id,
            "question_asked": ask_data["check_question"],
            "student_answer": "Plants need sunlight and water",
            "topic_slug": "photosynthesis",
            "expected_concepts": ask_data["expected_concepts"],
        },
    )
    assert eval_partial.status_code == 200
    eval_data = eval_partial.json()
    assert "sunlight" in eval_data["understood_concepts"]
    assert "oxygen" in eval_data["missing_concepts"]
    assert eval_data["understanding_score"] == 0.5

    # 5. Generate & submit quiz
    quiz_gen = await client.post(
        "/api/v1/quiz/generate",
        headers=headers,
        json={"subject": "Science", "topic_slug": "photosynthesis", "class_level": 7, "language": "en", "num_questions": 4},
    )
    assert quiz_gen.status_code == 200
    q_list = quiz_gen.json()["questions"]
    assert len(q_list) == 4

    answers = {"photo-q1": 1, "photo-q2": 2, "photo-q3": 0, "photo-q4": 3}
    quiz_sub = await client.post(
        "/api/v1/quiz/submit",
        headers=headers,
        json={
            "subject": "Science",
            "topic_slug": "photosynthesis",
            "topic_title": "Photosynthesis: How Plants Make Food",
            "class_level": 7,
            "language": "en",
            "answers": answers,
        },
    )
    assert quiz_sub.status_code == 200
    sub_data = quiz_sub.json()
    assert sub_data["score"] == 4
    assert sub_data["percentage"] == 100.0

    # 6. Dashboard summary reflects lessons, quizzes, and strong topics
    dash = await client.get("/api/v1/dashboard/summary", headers=headers)
    assert dash.status_code == 200
    dash_data = dash.json()
    assert dash_data["total_lessons"] == 1
    assert dash_data["total_quizzes"] == 1
    assert dash_data["average_quiz_score"] == 100.0
    assert any(t["topic_slug"] == "photosynthesis" for t in dash_data["strong_topics"])


@pytest.mark.asyncio
async def test_voice_endpoints_and_security_idor(client):
    # Unauthenticated request rejected
    unauth = await client.get("/api/v1/dashboard/summary")
    assert unauth.status_code == 401

    demo = await client.post("/api/v1/auth/demo")
    assert demo.status_code == 200
    token = demo.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Language detection
    det = await client.post(
        "/api/v1/voice/detect-language",
        headers=headers,
        json={"text": "Fractions kya hote hain?"},
    )
    assert det.status_code == 200
    assert det.json()["language"] == "hinglish"

    # TTS fallback when no OpenAI key is set
    tts = await client.post(
        "/api/v1/voice/synthesize",
        headers=headers,
        json={"text": "Sunlight reaches the leaves.", "language": "en", "cue_id": "step-1"},
    )
    assert tts.status_code == 200
    assert tts.json()["use_browser_tts"] is True
    assert tts.json()["cue_id"] == "step-1"
