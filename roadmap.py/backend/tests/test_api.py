import json
import os
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# Use an isolated SQLite temp file for automated unit verification of FastAPI routes & SQLAlchemy ORM
_tmp_db = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
_tmp_db.close()

os.environ["DATABASE_URL"] = f"sqlite:///{_tmp_db.name}"

from app.database import Base, get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.migrations import run_migrations  # noqa: E402
from app.rate_limit import reset_rate_limiter  # noqa: E402

test_engine = create_engine(os.environ["DATABASE_URL"], connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
run_migrations(test_engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


def run_verification():
    from fastapi.testclient import TestClient

    reset_rate_limiter()
    client = TestClient(app)

    # 1. Health + CORS check for http://localhost:5173
    r = client.get("/api/health", headers={"Origin": "http://localhost:5173"})
    assert r.status_code == 200, r.text
    assert r.json()["service"] == "CAREERPATH 90"
    assert r.headers.get("access-control-allow-origin") == "http://localhost:5173"
    assert r.headers.get("access-control-allow-credentials") == "true"

    # 2. GUEST: Generate 90-day roadmap WITHOUT authentication
    guest_gen = client.post(
        "/api/roadmaps/generate",
        json={
            "domain": "Software Engineer",
            "duration_days": 90,
            "skill_level": "Intermediate",
            "daily_hours": "2 Hours",
        },
    )
    assert guest_gen.status_code == 201, guest_gen.text
    guest_rm = guest_gen.json()
    assert guest_rm["is_guest"] is True
    assert guest_rm["id"] is None
    assert guest_rm["client_roadmap_id"]
    assert guest_rm["duration_days"] == 90
    assert len(guest_rm["days"]) == 90

    # Guest PDF export works without authentication
    guest_pdf = client.post(
        "/api/roadmaps/guest/pdf",
        json={
            "domain": guest_rm["domain"],
            "duration_days": guest_rm["duration_days"],
            "skill_level": guest_rm["skill_level"],
            "daily_hours": guest_rm["daily_hours"],
            "days": guest_rm["days"],
        },
    )
    assert guest_pdf.status_code == 200
    assert guest_pdf.content[:5] == b"%PDF-"

    # Guest optional-auth practice catalog endpoints work without auth
    assert client.get("/api/practice/coding?domain=Software%20Engineer").status_code == 200
    assert client.get("/api/practice/technical?domain=Software%20Engineer").status_code == 200
    assert client.get("/api/practice/hr").status_code == 200
    assert client.get("/api/practice/aptitude?category=All").status_code == 200
    assert client.get("/api/practice/projects?domain=Software%20Engineer").status_code == 200
    assert client.get("/api/practice/resume").status_code == 200
    assert client.get("/api/practice/mock-interviews?domain=Software%20Engineer").status_code == 200

    # Guest CareerBuddy works without auth
    cb_guest = client.post(
        "/api/chat/careerbuddy",
        json={"message": "How should I structure my resume?", "domain": "Software Engineer"},
    )
    assert cb_guest.status_code == 200, cb_guest.text
    assert cb_guest.json()["authenticated"] is False
    assert len(cb_guest.json()["reply"]) > 20

    # 3. Sign Up (/api/auth/signup) sets httpOnly cookies & returns token
    r = client.post(
        "/api/auth/signup",
        json={"full_name": "Aarav Test", "email": "aarav@example.com", "password": "Password123"},
    )
    assert r.status_code == 201, r.text
    token = r.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    assert "cp90_access_token" in r.cookies
    assert "cp90_refresh_token" in r.cookies

    # Duplicate signup returns safe conflict message
    dup = client.post(
        "/api/auth/signup",
        json={"full_name": "Aarav Clone", "email": "aarav@example.com", "password": "Password123"},
    )
    assert dup.status_code == 409

    # 4. Guest-to-account migration (idempotent!)
    guest_rm["days"][0]["is_completed"] = True
    guest_rm["days"][0]["user_notes"] = "Guest day 1 note"
    migrate_payload = {
        "roadmap": {
            "client_roadmap_id": guest_rm["client_roadmap_id"],
            "domain": guest_rm["domain"],
            "duration_days": guest_rm["duration_days"],
            "skill_level": guest_rm["skill_level"],
            "daily_hours": guest_rm["daily_hours"],
            "days": guest_rm["days"],
        },
        "progress": {
            "coding": [{"challenge_id": "swe_two_sum", "domain": "Software Engineer", "code": "def two_sum(): pass", "solved": True}],
            "technical": {"swe_t1": True},
            "hr": {"hr_intro": "My STAR intro"},
            "aptitude": [{"client_attempt_id": "att_1", "category": "All", "score": 5, "total": 6}],
            "projects": {"swe_p1": "In Progress"},
            "resume_items": {"res_1": True},
            "resume_bullets": ["Built a placement engine reducing prep overhead by 40%."],
            "mock_interviews": [{"client_session_id": "mock_1", "domain": "Software Engineer", "round_type": "Technical", "score": 80, "notes": "Solid", "duration_minutes": 10}],
            "learning_history": [{"client_event_id": "ev_1", "event_type": "day_completed", "title": "Completed Day 1", "domain": "Software Engineer"}],
        },
        "preferences": {"domain": "Software Engineer", "daily_hours": "2 Hours"},
        "conflict_resolution": "ask",
    }
    mig1 = client.post("/api/guest/migrate", headers=headers, json=migrate_payload)
    assert mig1.status_code == 200, mig1.text
    assert mig1.json()["status"] == "migrated"
    assert mig1.json()["migrated_counts"]["roadmaps_created"] == 1
    assert mig1.json()["migrated_counts"]["quizzes_merged"] == 1

    # Run migration a second time with same IDs -> strictly idempotent, no duplicates
    mig2 = client.post("/api/guest/migrate", headers=headers, json=migrate_payload)
    assert mig2.status_code == 200, mig2.text
    assert mig2.json()["status"] == "migrated"
    assert mig2.json()["migrated_counts"]["roadmaps_created"] == 0
    assert mig2.json()["migrated_counts"]["quizzes_merged"] == 0

    # Conflict check when migrating a DIFFERENT guest roadmap while account already has one
    other_rm = dict(guest_rm)
    other_rm["client_roadmap_id"] = "rm_second_guest_track"
    other_rm["domain"] = "AI Engineer"
    conflict_res = client.post(
        "/api/guest/migrate",
        headers=headers,
        json={"roadmap": other_rm, "conflict_resolution": "ask"},
    )
    assert conflict_res.status_code == 200
    assert conflict_res.json()["status"] == "conflict"

    # Resolve conflict with keep_both -> both roadmaps exist
    keep_res = client.post(
        "/api/guest/migrate",
        headers=headers,
        json={"roadmap": other_rm, "conflict_resolution": "keep_both"},
    )
    assert keep_res.status_code == 200
    assert keep_res.json()["status"] == "migrated"
    assert len(client.get("/api/roadmaps", headers=headers).json()) == 2

    # 5. Signin + Refresh + Forgot Password + Logout
    bad_r = client.post(
        "/api/auth/signin",
        json={"email": "aarav@example.com", "password": "WrongPassword1"},
    )
    assert bad_r.status_code == 401
    assert bad_r.json()["detail"] == "Invalid email or password."

    good_r = client.post(
        "/api/auth/signin",
        json={"email": "aarav@example.com", "password": "Password123", "remember_me": True},
    )
    assert good_r.status_code == 200, good_r.text

    ref_r = client.post("/api/auth/refresh")
    assert ref_r.status_code == 200, ref_r.text

    fp_unknown = client.post("/api/auth/forgot-password", json={"email": "nobody@example.com"})
    fp_known = client.post("/api/auth/forgot-password", json={"email": "aarav@example.com"})
    assert fp_unknown.status_code == 200 and fp_known.status_code == 200
    # Safe non-enumerating responses must match identically
    assert fp_unknown.json()["message"] == fp_known.json()["message"]

    # 6. Registered user roadmap, practice, history & analytics
    r = client.post(
        "/api/roadmaps/generate",
        headers=headers,
        json={
            "domain": "AI Engineer",
            "duration_days": 90,
            "skill_level": "Intermediate",
            "daily_hours": "2 Hours",
        },
    )
    assert r.status_code == 201, r.text
    rm = r.json()
    assert rm["is_guest"] is False
    rm_id = rm["id"]

    r = client.post(
        f"/api/roadmaps/{rm_id}/days/1/toggle",
        headers=headers,
        json={"completed": True, "notes": "Completed Day 1 notes"},
    )
    assert r.status_code == 200, r.text
    assert r.json()["is_completed"] is True

    coding = client.get("/api/practice/coding?domain=AI%20Engineer", headers=headers).json()["items"]
    assert len(coding) >= 3
    assert client.post(f"/api/practice/coding/{coding[0]['id']}/solve", headers=headers, json={"code": "print(1)"}).status_code == 200

    tech = client.get("/api/practice/technical?domain=AI%20Engineer", headers=headers).json()["items"]
    assert client.post(f"/api/practice/technical/{tech[0]['id']}/toggle", headers=headers).status_code == 200

    hr = client.get("/api/practice/hr", headers=headers).json()["items"]
    assert client.put(f"/api/practice/hr/{hr[0]['id']}", headers=headers, json={"answer": "STAR response"}).status_code == 200

    apt = client.get("/api/practice/aptitude?category=All", headers=headers).json()["items"]
    assert client.post("/api/practice/aptitude/submit", headers=headers, json={"category": "All", "score": 6, "total": len(apt)}).status_code == 200

    proj = client.get("/api/practice/projects?domain=AI%20Engineer", headers=headers).json()["items"]
    assert client.put(f"/api/practice/projects/{proj[0]['id']}", headers=headers, json={"status": "In Progress"}).status_code == 200

    res = client.get("/api/practice/resume", headers=headers).json()
    assert client.post(f"/api/practice/resume/{res['items'][0]['id']}/toggle", headers=headers).status_code == 200
    assert client.put("/api/practice/resume/bullets", headers=headers, json={"bullets": ["Engineered RAG API."]}).status_code == 200

    assert client.post(
        "/api/practice/mock-interviews",
        headers=headers,
        json={"domain": "AI Engineer", "round_type": "Technical", "score": 85, "notes": "Good", "duration_minutes": 10},
    ).status_code == 200

    an = client.get("/api/analytics/dashboard", headers=headers)
    assert an.status_code == 200, an.text
    assert an.json()["placement_readiness_score"] > 0

    hist = client.get("/api/analytics/history", headers=headers)
    assert hist.status_code == 200, hist.text
    assert len(hist.json()["quiz_history"]) >= 2
    assert len(hist.json()["learning_history"]) >= 1

    pdf_res = client.get(f"/api/roadmaps/{rm_id}/pdf", headers=headers)
    assert pdf_res.status_code == 200
    assert pdf_res.content[:5] == b"%PDF-"

    # Logout clears session
    out_r = client.post("/api/auth/logout")
    assert out_r.status_code == 200

    # Rate limiter triggers 429 on excessive signin attempts
    for i in range(25):
        rl = client.post("/api/auth/signin", json={"email": "aarav@example.com", "password": "WrongPassword1"})
        if rl.status_code == 429:
            break
    else:
        raise AssertionError("Expected auth rate limiter to return HTTP 429")

    # 7. Verify all 23 domains (14 original + 9 new, zero duplicates)
    from app.roadmap_generator import DOMAIN_CURRICULA

    assert len(DOMAIN_CURRICULA) == 23, f"Expected 23 domains, got {len(DOMAIN_CURRICULA)}"

    # Test 3 new domains at 30, 90, 120 days as guest + practice/quiz/interview endpoints
    for new_dom, days_cnt in [
        ("UI/UX Designer", 30),
        ("Blockchain Developer", 90),
        ("Embedded Systems / IoT Engineer", 120),
    ]:
        g_res = client.post(
            "/api/roadmaps/generate",
            json={"domain": new_dom, "duration_days": days_cnt, "skill_level": "Beginner", "daily_hours": "3 Hours"},
        )
        assert g_res.status_code == 201, g_res.text
        g_rm = g_res.json()
        assert g_rm["is_guest"] is True and len(g_rm["days"]) == days_cnt
        assert len(g_rm["days"][0]["resources"]) >= 1
        assert len(client.get(f"/api/practice/coding?domain={new_dom}").json()["items"]) == 3
        assert len(client.get(f"/api/practice/technical?domain={new_dom}").json()["items"]) >= 4
        assert len(client.get(f"/api/practice/projects?domain={new_dom}").json()["items"]) == 3
        assert len(client.get(f"/api/practice/mock-interviews?domain={new_dom}").json()["prompts"]) >= 4

    # Re-test 3 of the original 14 domains
    for orig_dom in ["Data Analyst", "Software Engineer", "DevOps Engineer"]:
        o_res = client.post(
            "/api/roadmaps/generate",
            json={"domain": orig_dom, "duration_days": 60, "skill_level": "Intermediate", "daily_hours": "2 Hours"},
        )
        assert o_res.status_code == 201 and len(o_res.json()["days"]) == 60

    # 8. PHOENIX.AI: missing key, Gemini API forwarding (context + 20-msg history + SSE), upstream error & max length
    from app.config import settings as app_settings

    original_gemini_key = app_settings.GEMINI_API_KEY
    original_gemini_model = app_settings.GEMINI_MODEL
    try:
        # 8a. Missing key must return honest "not connected" message (never a canned template)
        app_settings.GEMINI_API_KEY = ""
        unconf_res = client.post(
            "/api/chat/careerbuddy",
            json={"message": "what is data", "domain": "Data Engineer", "skill_level": "Beginner", "current_day": 1},
        )
        assert unconf_res.status_code == 200
        assert unconf_res.json()["reply"] == "PHOENIX.AI is not connected yet. Please check the server configuration."
        assert unconf_res.json()["mode"] == "unconfigured" and unconf_res.json()["error"] is True

        unconf_sse = client.post("/api/chat/careerbuddy", json={"message": "what is data", "stream": True})
        assert unconf_sse.status_code == 200
        assert "PHOENIX.AI is not connected yet. Please check the server configuration." in unconf_sse.text
        assert "data: [DONE]" in unconf_sse.text

        # 8b. Configured GEMINI_API_KEY forwards system prompt, student context, and last 20 messages
        app_settings.GEMINI_API_KEY = "test-gemini-secret-key"
        app_settings.GEMINI_MODEL = "gemini-2.5-flash"
        captured_requests = []

        class _FakeHTTPResponse:
            def __init__(self, body_bytes: bytes):
                self._lines = body_bytes.splitlines(keepends=True)
                self._raw = body_bytes

            def read(self):
                return self._raw

            def __iter__(self):
                return iter(self._lines)

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

        def fake_urlopen(req, timeout=20):
            captured_requests.append(
                {
                    "url": req.full_url,
                    "headers": {k.lower(): v for k, v in req.header_items()},
                    "body": json.loads(req.data.decode("utf-8")),
                }
            )
            if ":streamGenerateContent" in req.full_url:
                sse_bytes = (
                    'data: {"candidates":[{"content":{"parts":[{"text":"Data is raw facts "}]}}]}\n\n'
                    'data: {"candidates":[{"content":{"parts":[{"text":"used in pipelines."}]}}]}\n\n'
                ).encode("utf-8")
                return _FakeHTTPResponse(sse_bytes)
            resp_bytes = json.dumps(
                {"candidates": [{"content": {"parts": [{"text": "Specific Gemini explanation for Data Engineer."}]}}]}
            ).encode("utf-8")
            return _FakeHTTPResponse(resp_bytes)

        history_20 = [
            {"role": "user" if i % 2 == 0 else "assistant", "content": f"Message {i}"}
            for i in range(20)
        ]
        with patch("urllib.request.urlopen", side_effect=fake_urlopen):
            cb1 = client.post(
                "/api/chat/careerbuddy",
                json={
                    "message": "what is data",
                    "domain": "Data Engineer",
                    "duration_days": 90,
                    "skill_level": "Intermediate",
                    "degree": "MCA",
                    "current_day": 3,
                    "current_topic": "SQL & ETL",
                    "history": history_20,
                },
            )
            assert cb1.status_code == 200
            assert cb1.json()["reply"] == "Specific Gemini explanation for Data Engineer."
            assert cb1.json()["mode"] == "ai"

            sent = captured_requests[-1]
            assert sent["url"].endswith("/v1beta/models/gemini-2.5-flash:generateContent")
            assert "test-gemini-secret-key" not in sent["url"]
            assert sent["headers"].get("x-goog-api-key") == "test-gemini-secret-key"
            sys_text = sent["body"]["systemInstruction"]["parts"][0]["text"]
            assert "You are PHOENIX.AI, the AI mentor inside IDESTIN 360." in sys_text
            assert "Data Engineer" in sys_text and "Intermediate" in sys_text and "MCA" in sys_text and "Day 3 (SQL & ETL)" in sys_text
            # All 20 history messages plus the new prompt are forwarded in Gemini contents
            all_sent_text = " ".join(p["text"] for c in sent["body"]["contents"] for p in c["parts"])
            assert "Message 0" in all_sent_text and "Message 19" in all_sent_text and "what is data" in all_sent_text

            cb_stream = client.post(
                "/api/chat/careerbuddy",
                json={"message": "what is a data pipeline", "domain": "Data Engineer", "stream": True},
            )
            assert cb_stream.status_code == 200
            assert "Data is raw facts " in cb_stream.text and "used in pipelines." in cb_stream.text
            assert "data: [DONE]" in cb_stream.text

        # 8c. Upstream error, quota limit, auth failure, and model fallback must handle gracefully without leaking key
        with patch("urllib.request.urlopen", side_effect=TimeoutError("timed out")):
            err_res = client.post("/api/chat/careerbuddy", json={"message": "explain REST API"})
            assert err_res.status_code == 200
            assert err_res.json()["reply"] == "PHOENIX.AI is busy, please try again."
            assert err_res.json()["mode"] == "busy" and err_res.json()["error"] is True
            assert "test-gemini-secret-key" not in err_res.text

        import urllib.error as _uerr
        with patch("urllib.request.urlopen", side_effect=_uerr.HTTPError("https://example.com", 429, "Quota", {}, None)):
            q_res = client.post("/api/chat/careerbuddy", json={"message": "explain REST API"})
            assert q_res.status_code == 200
            assert q_res.json()["mode"] == "quota" and q_res.json()["error"] is True
            assert "quota" in q_res.json()["reply"].lower()
            assert "test-gemini-secret-key" not in q_res.text

        app_settings.GEMINI_MODEL = "missing-custom-model"
        seen_models = []
        def fallback_urlopen(req, timeout=20):
            seen_models.append(req.full_url)
            if "missing-custom-model" in req.full_url:
                raise _uerr.HTTPError(req.full_url, 404, "Not Found", {}, None)
            return _FakeHTTPResponse(
                json.dumps({"candidates": [{"content": {"parts": [{"text": "Fallback Gemini 2.5 reply."}]}}]}).encode("utf-8")
            )

        with patch("urllib.request.urlopen", side_effect=fallback_urlopen):
            fb_res = client.post("/api/chat/careerbuddy", json={"message": "explain REST API"})
            assert fb_res.status_code == 200
            assert fb_res.json()["mode"] == "ai"
            assert fb_res.json()["reply"] == "Fallback Gemini 2.5 reply."
            assert len(seen_models) == 2 and "gemini-2.5-flash" in seen_models[1]

        # When SSE streaming times out before emitting chunks, fallback cleanly to sync generateContent
        app_settings.GEMINI_MODEL = "gemini-2.5-flash"
        def sse_timeout_then_sync(req, timeout=20):
            if ":streamGenerateContent" in req.full_url:
                raise TimeoutError("SSE handshake timed out")
            return _FakeHTTPResponse(
                json.dumps({"candidates": [{"content": {"parts": [{"text": "Sync fallback answer."}]}}]}).encode("utf-8")
            )

        with patch("urllib.request.urlopen", side_effect=sse_timeout_then_sync):
            sse_fb = client.post("/api/chat/careerbuddy", json={"message": "explain ETL", "stream": True})
            assert sse_fb.status_code == 200
            assert "Sync fallback answer." in sse_fb.text and '"mode": "ai"' in sse_fb.text
            assert "data: [DONE]" in sse_fb.text

        # 8d. Message over 2000 chars rejected cleanly by validation
        too_long = client.post("/api/chat/careerbuddy", json={"message": "a" * 2001})
        assert too_long.status_code == 422
    finally:
        app_settings.GEMINI_API_KEY = original_gemini_key
        app_settings.GEMINI_MODEL = original_gemini_model

    # 9. Verify custom Fix Days (7, 15, 45, 200, 365) + Degree + Guest Migration of Degree + PHOENIX.AI name
    for custom_days in [7, 15, 45, 200, 365]:
        c_res = client.post(
            "/api/roadmaps/generate",
            json={
                "domain": "Software Engineer",
                "duration_days": custom_days,
                "skill_level": "Intermediate",
                "daily_hours": "2 Hours",
                "degree": "B.E / B.Tech",
            },
        )
        assert c_res.status_code == 201, c_res.text
        c_rm = c_res.json()
        assert c_rm["duration_days"] == custom_days
        assert len(c_rm["days"]) == custom_days
        assert c_rm["degree"] == "B.E / B.Tech"
        assert c_rm["days"][0]["day_number"] == 1 and c_rm["days"][-1]["day_number"] == custom_days
        assert all(d["topic"] and d["objectives"] for d in c_rm["days"])

    # Invalid day count (<7 or >365) rejected cleanly with 422
    assert client.post("/api/roadmaps/generate", json={"domain": "Software Engineer", "duration_days": 6}).status_code == 422
    assert client.post("/api/roadmaps/generate", json={"domain": "Software Engineer", "duration_days": 366}).status_code == 422

    # Guest migration preserves degree
    deg_su = client.post(
        "/api/auth/signup",
        json={"full_name": "Degree Student", "email": "degree@example.com", "password": "Password123"},
    )
    assert deg_su.status_code == 201
    deg_headers = {"Authorization": f"Bearer {deg_su.json()['access_token']}"}
    deg_rm = client.post(
        "/api/roadmaps/generate",
        json={"domain": "UI/UX Designer", "duration_days": 15, "skill_level": "Beginner", "daily_hours": "2 Hours", "degree": "B.Sc"},
    ).json()
    deg_mig = client.post(
        "/api/guest/migrate",
        headers=deg_headers,
        json={
            "roadmap": {
                "client_roadmap_id": deg_rm["client_roadmap_id"],
                "domain": deg_rm["domain"],
                "duration_days": 15,
                "skill_level": "Beginner",
                "daily_hours": "2 Hours",
                "degree": "B.Sc",
                "days": deg_rm["days"],
            },
            "preferences": {"degree": "B.Sc"},
            "conflict_resolution": "keep_both",
        },
    )
    assert deg_mig.status_code == 200 and deg_mig.json()["active_roadmap"]["degree"] == "B.Sc"

    # 10. POST /api/code/check: Python, JavaScript, security sandbox limits, unsupported languages, no progress save
    rate_limiter_ok = """from collections import deque

class RateLimiter:
    def __init__(self, k=3, w=10):
        self.k = k
        self.w = w
        self.hits = {}

    def allow(self, user_id: str, timestamp: int) -> bool:
        q = self.hits.setdefault(user_id, deque())
        while q and q[0] <= timestamp - self.w:
            q.popleft()
        if len(q) < self.k:
            q.append(timestamp)
            return True
        return False
"""
    chk_pass = client.post(
        "/api/code/check",
        json={"challenge_id": "software_engineer_c1", "code": rate_limiter_ok, "domain": "Software Engineer"},
    )
    assert chk_pass.status_code == 200, chk_pass.text
    pass_data = chk_pass.json()
    assert pass_data["status"] == "ok" and pass_data["passed_count"] == 4 and pass_data["total_count"] == 4
    assert pass_data["results"][0]["hidden"] is False and "input" in pass_data["results"][0]
    for hidden_item in pass_data["results"][1:]:
        assert hidden_item["hidden"] is True
        assert "input" not in hidden_item and "expected" not in hidden_item and "actual" not in hidden_item

    # Wrong RateLimiter fails with expected vs actual shown for Sample Test only
    rate_limiter_bad = "class RateLimiter:\n    def allow(self, user_id: str, timestamp: int) -> bool:\n        return True\n"
    chk_fail = client.post("/api/code/check", json={"challenge_id": "software_engineer_c1", "code": rate_limiter_bad})
    assert chk_fail.status_code == 200
    fail_data = chk_fail.json()
    assert fail_data["status"] == "ok" and fail_data["passed_count"] == 0
    assert fail_data["results"][0]["passed"] is False
    assert "[True, True, True, False]" in fail_data["results"][0]["expected"]
    assert "[True, True, True, True]" in fail_data["results"][0]["actual"]

    # JavaScript (Node) challenge check
    js_flatten = "function flatten(arr) { return arr.reduce((acc, v) => acc.concat(Array.isArray(v) ? flatten(v) : [v]), []); }"
    chk_js = client.post("/api/code/check", json={"challenge_id": "fe_c2", "code": js_flatten})
    assert chk_js.status_code == 200 and chk_js.json()["passed_count"] == 4

    # Safe stdlib (urllib.parse) works while unsafe modules/file/network access are blocked
    mob_ok = "from urllib.parse import urlparse, parse_qs\ndef parse_deep_link(uri: str):\n    p = urlparse(uri)\n    parts = [x for x in p.path.strip('/').split('/') if x]\n    return {'route': parts[0] if parts else '', 'day': parts[-1] if parts else '', 'tab': (parse_qs(p.query).get('tab') or [''])[0]}\n"
    chk_mob = client.post("/api/code/check", json={"challenge_id": "mob_c3", "code": mob_ok})
    assert chk_mob.status_code == 200 and chk_mob.json()["passed_count"] == 4

    # Syntax error returns line number and sanitized message (no server paths)
    chk_syntax = client.post("/api/code/check", json={"challenge_id": "software_engineer_c2", "code": "def two_sum(nums, target\n    return []"})
    assert chk_syntax.status_code == 200 and chk_syntax.json()["status"] == "compile_error"
    assert chk_syntax.json()["error"]["line"] == 1
    assert "roadmap.py" not in chk_syntax.text

    # Infinite loop times out cleanly without hanging the server
    chk_loop = client.post("/api/code/check", json={"challenge_id": "software_engineer_c2", "code": "while True:\n    pass\n"})
    assert chk_loop.status_code == 200 and chk_loop.json()["status"] == "timeout"

    # Huge print loop hits output cap cleanly
    chk_spam = client.post("/api/code/check", json={"challenge_id": "software_engineer_c2", "code": "for _ in range(100000):\n    print('X' * 100)\n"})
    assert chk_spam.status_code == 200 and chk_spam.json()["status"] == "runtime_error"
    assert "Output limit exceeded" in chk_spam.json()["error"]["message"]

    # Blocked filesystem & network & env access
    chk_env = client.post("/api/code/check", json={"challenge_id": "software_engineer_c2", "code": "data = open('backend/.env').read()\n"})
    assert chk_env.status_code == 200 and chk_env.json()["status"] == "runtime_error"
    chk_net = client.post("/api/code/check", json={"challenge_id": "software_engineer_c2", "code": "import socket\ns = socket.socket()\n"})
    assert chk_net.status_code == 200 and chk_net.json()["status"] == "runtime_error"
    chk_os = client.post("/api/code/check", json={"challenge_id": "software_engineer_c2", "code": "import os\nprint(os.environ)\n"})
    assert chk_os.status_code == 200 and chk_os.json()["status"] == "runtime_error"

    # Unsupported language (Solidity) & unknown challenge
    chk_sol = client.post("/api/code/check", json={"challenge_id": "bc_c3", "code": "contract SafeVault {}"})
    assert chk_sol.status_code == 200 and chk_sol.json()["status"] == "unsupported"
    assert "coming soon" in chk_sol.json()["message"]
    chk_unk = client.post("/api/code/check", json={"challenge_id": "unknown_xyz", "code": "def f(): pass"})
    assert chk_unk.status_code == 200 and chk_unk.json()["status"] == "unsupported"
    assert "not available" in chk_unk.json()["message"]

    # Confirm Check works for signed-in users AND does NOT modify Readiness Score or solved count
    before_analytics = client.get("/api/analytics/dashboard", headers=deg_headers).json()
    chk_auth = client.post(
        "/api/code/check",
        headers=deg_headers,
        json={"challenge_id": "ux_c2", "code": "def validate_spacing_tokens(tokens, base=4):\n    off = [k for k, v in tokens.items() if v <= 0 or v % base != 0]\n    return {'valid': len(off) == 0, 'off_grid': off}\n"},
    )
    assert chk_auth.status_code == 200 and chk_auth.json()["passed_count"] == 4
    after_analytics = client.get("/api/analytics/dashboard", headers=deg_headers).json()
    assert after_analytics["placement_readiness_score"] == before_analytics["placement_readiness_score"]
    assert after_analytics["readiness_breakdown"]["coding_pct"] == before_analytics["readiness_breakdown"]["coding_pct"]

    # 11. Verify PDF Study Content Uniqueness, Topic Specificity & Legacy Upgrade (Days 1-90)
    from app.content import is_generic_or_placeholder
    from app.roadmap_generator import generate_roadmap_days

    ai_90 = generate_roadmap_days("AI Engineer", 90, "Intermediate", "2 Hours", "B.Tech")
    assert len(ai_90) == 90
    assert len({d["objectives"][0] for d in ai_90}) == 90
    assert len({d["coding_exercises"][0] for d in ai_90}) == 90
    assert len({tuple(d["interview_questions"]) for d in ai_90}) == 90
    assert len({d["mini_assignment"] for d in ai_90}) == 90
    assert all(not is_generic_or_placeholder(d["objectives"][0]) for d in ai_90)
    assert all(not is_generic_or_placeholder(d["coding_exercises"][0]) for d in ai_90)
    assert all(not is_generic_or_placeholder(d["mini_assignment"]) for d in ai_90)

    # Check another domain + custom duration (e.g., Data Analyst 60d, 1 Hour vs 3 Hours)
    da_1h = generate_roadmap_days("Data Analyst", 60, "Beginner", "1 Hour", "B.Com")
    da_3h = generate_roadmap_days("Data Analyst", 60, "Advanced", "3 Hours", "M.Tech")
    assert len({d["objectives"][0] for d in da_1h}) == 60
    assert len({d["coding_exercises"][0] for d in da_3h}) == 60
    assert sum(len(d["coding_exercises"][0]) for d in da_1h) < sum(len(d["coding_exercises"][0]) for d in da_3h)

    # Legacy boilerplate payload passed to guest PDF export must auto-upgrade before rendering PDF
    legacy_guest_days = [
        {
            "day_number": i,
            "phase_number": 1,
            "phase_name": "FOUNDATION",
            "topic": ai_90[i - 1]["topic"],
            "estimated_hours": "2 Hours",
            "objectives": [f"Master the core concepts of {ai_90[i - 1]['topic']} for AI Engineer interviews."],
            "coding_exercises": [
                f"Implement a clean, edge-case-safe solution demonstrating {ai_90[i - 1]['topic']} (Intermediate tier)."
            ],
            "interview_questions": [
                f"Explain {ai_90[i - 1]['topic']} to a senior AI Engineer interviewer using a concrete production example."
            ],
            "mini_assignment": f"Day {i} Deliverable: Create a documented repository note or working snippet on '{ai_90[i - 1]['topic']}'.",
            "resources": [],
            "is_completed": False,
            "user_notes": "",
        }
        for i in range(1, 16)
    ]
    upgraded_pdf_res = client.post(
        "/api/roadmaps/guest/pdf",
        json={
            "domain": "AI Engineer",
            "duration_days": 15,
            "skill_level": "Intermediate",
            "daily_hours": "2 Hours",
            "days": legacy_guest_days,
        },
    )
    assert upgraded_pdf_res.status_code == 200
    assert upgraded_pdf_res.content[:5] == b"%PDF-"

    # 12. Verify Daily LeetCode Coding Practice API, Domain Differentiation, Difficulty & Sandbox Check
    d1_py = client.get("/api/practice/coding?domain=Python%20Developer&day_number=1&skill_level=Beginner&duration_days=90").json()["items"]
    d2_py = client.get("/api/practice/coding?domain=Python%20Developer&day_number=2&skill_level=Beginner&duration_days=90").json()["items"]
    d3_py = client.get("/api/practice/coding?domain=Python%20Developer&day_number=3&skill_level=Beginner&duration_days=90").json()["items"]
    assert len(d1_py) == 3 and len(d2_py) == 3 and len(d3_py) == 3
    for item in d1_py + d2_py + d3_py:
        assert isinstance(item["leetcode_number"], int) and item["leetcode_number"] > 0
        assert item["leetcode_url"].startswith("https://leetcode.com/problems/")
        assert item["difficulty"] in ("Easy", "Medium", "Hard")
    nums_3days = [x["leetcode_number"] for x in d1_py + d2_py + d3_py]
    assert len(set(nums_3days)) == 9

    d1_da = client.get("/api/practice/coding?domain=Data%20Analyst&day_number=1&skill_level=Beginner&duration_days=90").json()["items"]
    d1_ai = client.get("/api/practice/coding?domain=AI%20Engineer&day_number=1&skill_level=Beginner&duration_days=90").json()["items"]
    assert [x["leetcode_number"] for x in d1_da] != [x["leetcode_number"] for x in d1_py]
    assert [x["leetcode_number"] for x in d1_da] != [x["leetcode_number"] for x in d1_ai]
    assert any(n in [x["leetcode_number"] for x in d1_da] for n in (175, 181, 183, 584))

    adv_late = client.get("/api/practice/coding?domain=Software%20Engineer&day_number=85&skill_level=Advanced&duration_days=90").json()["items"]
    assert any(x["difficulty"] in ("Medium", "Hard") for x in adv_late)

    # Solving legacy software_engineer_c1 must NOT transfer solved status to new LeetCode challenges
    swe_items = client.get("/api/practice/coding?domain=Software%20Engineer&day_number=1").json()["items"]
    assert all(not item["solved"] for item in swe_items)

    # Python LeetCode sandbox check passes on Two Sum, while SQL returns safe unsupported notice
    lc1_chk = client.post(
        "/api/code/check",
        json={
            "challenge_id": "python_developer_lc_1",
            "code": "def twoSum(nums, target):\n    seen = {}\n    for i, x in enumerate(nums):\n        if target - x in seen:\n            return [seen[target - x], i]\n        seen[x] = i\n",
        },
    )
    assert lc1_chk.status_code == 200 and lc1_chk.json()["passed_count"] == 3
    sql_chk = client.post("/api/code/check", json={"challenge_id": "data_analyst_lc_175", "code": "SELECT 1;"})
    assert sql_chk.status_code == 200 and sql_chk.json()["status"] == "unsupported"

    print("ALL HYBRID AUTH, 23 DOMAINS, CUSTOM DAYS (7-365), DEGREE, PHOENIX.AI, CODE CHECK SANDBOX & BACKEND ENDPOINTS VERIFIED SUCCESSFULLY!")


if __name__ == "__main__":
    try:
        run_verification()
    finally:
        test_engine.dispose()
        if os.path.exists(_tmp_db.name):
            os.remove(_tmp_db.name)
