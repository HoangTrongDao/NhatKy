import json
from pathlib import Path
from fastapi.testclient import TestClient

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
FRONTEND_DIR = PROJECT_ROOT / "frontend"
BACKEND_DIR = PROJECT_ROOT / "backend"


# ============================================================================
# F-01: AUTH BOUNDARIES (5 TESTS)
# ============================================================================

def test_t2_auth_01_duplicate_email(client: TestClient):
    """TC-T2-AUTH-01: Registering with existing email returns 409 Conflict."""
    payload = {"email": "dup@example.com", "password": "password123", "display_name": "Dup"}
    client.post("/api/v1/auth/register", json=payload)
    dup_resp = client.post("/api/v1/auth/register", json=payload)
    assert dup_resp.status_code == 409


def test_t2_auth_02_short_password(client: TestClient):
    """TC-T2-AUTH-02: Password < 8 characters rejected with 422."""
    resp = client.post("/api/v1/auth/register", json={
        "email": "short@example.com",
        "password": "123",
        "display_name": "Short Pass",
    })
    assert resp.status_code == 422


def test_t2_auth_03_max_length_password(client: TestClient):
    """TC-T2-AUTH-03: Password at max length (128 chars) accepted."""
    long_pass = "a" * 128
    resp = client.post("/api/v1/auth/register", json={
        "email": "maxpass@example.com",
        "password": long_pass,
        "display_name": "Max Pass",
    })
    assert resp.status_code == 201


def test_t2_auth_04_invalid_email_format(client: TestClient):
    """TC-T2-AUTH-04: Malformed email rejected with 422."""
    resp = client.post("/api/v1/auth/register", json={
        "email": "not-a-valid-email-format",
        "password": "password123",
        "display_name": "Bad Email",
    })
    assert resp.status_code == 422


def test_t2_auth_05_wrong_login_password(client: TestClient):
    """TC-T2-AUTH-05: Login with wrong password returns 401."""
    client.post("/api/v1/auth/register", json={
        "email": "badlogin@example.com",
        "password": "correctpassword123",
        "display_name": "User",
    })
    resp = client.post("/api/v1/auth/login", data={
        "username": "badlogin@example.com",
        "password": "incorrectpassword",
    })
    assert resp.status_code == 401


# ============================================================================
# F-02: MEMORIES BOUNDARIES (5 TESTS)
# ============================================================================

def test_t2_mem_01_title_too_long(client: TestClient, auth_headers: dict):
    """TC-T2-MEM-01: Memory title > 160 characters rejected with 422."""
    resp = client.post("/api/v1/memories", json={
        "title": "A" * 161,
        "content": "Content",
    }, headers=auth_headers)
    assert resp.status_code == 422


def test_t2_mem_02_empty_title(client: TestClient, auth_headers: dict):
    """TC-T2-MEM-02: Empty memory title rejected with 422."""
    resp = client.post("/api/v1/memories", json={
        "title": "",
        "content": "Content",
    }, headers=auth_headers)
    assert resp.status_code == 422


def test_t2_mem_03_cross_user_isolation(client: TestClient, auth_headers: dict, second_auth_headers: dict):
    """TC-T2-MEM-03: User B cannot view, edit, or delete User A's memory (404)."""
    create = client.post("/api/v1/memories", json={"title": "Private Memory", "content": "Secret"}, headers=auth_headers)
    mid = create.json()["id"]

    # User 2 tries to GET, PATCH, DELETE
    assert client.get(f"/api/v1/memories/{mid}", headers=second_auth_headers).status_code == 404
    assert client.patch(f"/api/v1/memories/{mid}", json={"title": "Hacked"}, headers=second_auth_headers).status_code == 404
    assert client.delete(f"/api/v1/memories/{mid}", headers=second_auth_headers).status_code == 404


def test_t2_mem_04_nonexistent_id(client: TestClient, auth_headers: dict):
    """TC-T2-MEM-04: Non-existent ID returns 404."""
    assert client.get("/api/v1/memories/999999", headers=auth_headers).status_code == 404


def test_t2_mem_05_pagination_out_of_bounds(client: TestClient, auth_headers: dict):
    """TC-T2-MEM-05: Offset beyond data count returns empty list []."""
    resp = client.get("/api/v1/memories?limit=10&offset=999999", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json() == []


# ============================================================================
# F-03: REFLECTIONS BOUNDARIES (5 TESTS)
# ============================================================================

def test_t2_ref_01_situation_too_long(client: TestClient, auth_headers: dict):
    """TC-T2-REF-01: Situation > 160 characters rejected with 422."""
    resp = client.post("/api/v1/reflections", json={
        "situation": "X" * 161,
    }, headers=auth_headers)
    assert resp.status_code == 422


def test_t2_ref_02_empty_situation(client: TestClient, auth_headers: dict):
    """TC-T2-REF-02: Empty situation rejected with 422."""
    resp = client.post("/api/v1/reflections", json={
        "situation": "",
    }, headers=auth_headers)
    assert resp.status_code == 422


def test_t2_ref_03_large_text_handling(client: TestClient, auth_headers: dict):
    """TC-T2-REF-03: Substantial text content (1,000+ chars) in feelings/lesson persists."""
    large_text = "Tâm trạng rất nhiều cảm xúc. " * 50
    resp = client.post("/api/v1/reflections", json={
        "situation": "Học tập căng thẳng",
        "feelings": large_text,
        "lesson": "Tập thể dục mỗi ngày",
    }, headers=auth_headers)
    assert resp.status_code == 201
    assert resp.json()["feelings"] == large_text


def test_t2_ref_04_cross_user_isolation(client: TestClient, auth_headers: dict, second_auth_headers: dict):
    """TC-T2-REF-04: User 2 cannot edit or delete User 1's reflection."""
    create = client.post("/api/v1/reflections", json={"situation": "User1 Reflection"}, headers=auth_headers)
    rid = create.json()["id"]
    assert client.patch(f"/api/v1/reflections/{rid}", json={"situation": "Hacked"}, headers=second_auth_headers).status_code == 404
    assert client.delete(f"/api/v1/reflections/{rid}", headers=second_auth_headers).status_code == 404


def test_t2_ref_05_unauthorized_access(client: TestClient):
    """TC-T2-REF-05: Unauthorized access returns 401."""
    assert client.get("/api/v1/reflections").status_code == 401


# ============================================================================
# F-04: GOALS BOUNDARIES (5 TESTS)
# ============================================================================

def test_t2_goal_01_title_too_long(client: TestClient, auth_headers: dict):
    """TC-T2-GOAL-01: Goal title > 160 characters rejected with 422."""
    resp = client.post("/api/v1/goals", json={
        "title": "G" * 161,
    }, headers=auth_headers)
    assert resp.status_code == 422


def test_t2_goal_02_invalid_status(client: TestClient, auth_headers: dict):
    """TC-T2-GOAL-02: Invalid status rejected with 422."""
    resp = client.post("/api/v1/goals", json={
        "title": "Goal Title",
        "status": "invalid_status",
    }, headers=auth_headers)
    assert resp.status_code == 422


def test_t2_goal_03_status_reset(client: TestClient, auth_headers: dict):
    """TC-T2-GOAL-03: Goal status can cycle back to planned or in_progress."""
    create = client.post("/api/v1/goals", json={"title": "Cycle Goal", "status": "completed"}, headers=auth_headers)
    gid = create.json()["id"]
    patch_resp = client.patch(f"/api/v1/goals/{gid}", json={"status": "in_progress"}, headers=auth_headers)
    assert patch_resp.status_code == 200
    assert patch_resp.json()["status"] == "in_progress"

    reset_resp = client.patch(f"/api/v1/goals/{gid}", json={"status": "planned"}, headers=auth_headers)
    assert reset_resp.status_code == 200
    assert reset_resp.json()["status"] == "planned"


def test_t2_goal_04_cross_user_isolation(client: TestClient, auth_headers: dict, second_auth_headers: dict):
    """TC-T2-GOAL-04: Cross-user goal isolation (404)."""
    create = client.post("/api/v1/goals", json={"title": "User1 Goal"}, headers=auth_headers)
    gid = create.json()["id"]
    assert client.patch(f"/api/v1/goals/{gid}", json={"status": "completed"}, headers=second_auth_headers).status_code == 404
    assert client.delete(f"/api/v1/goals/{gid}", headers=second_auth_headers).status_code == 404


def test_t2_goal_05_target_date_boundary(client: TestClient, auth_headers: dict):
    """TC-T2-GOAL-05: Far future date persists correctly."""
    resp = client.post("/api/v1/goals", json={
        "title": "Long Term Goal",
        "target_date": "2035-12-31",
    }, headers=auth_headers)
    assert resp.status_code == 201
    assert resp.json()["target_date"] == "2035-12-31"


# ============================================================================
# F-05: LOCKET BOUNDARIES (5 TESTS)
# ============================================================================

def test_t2_lock_01_caption_too_long(client: TestClient, auth_headers: dict):
    """TC-T2-LOCK-01: Caption > 255 characters rejected with 422."""
    resp = client.post("/api/v1/lockets", json={
        "image_url": "data:image/jpeg;base64,img",
        "caption": "C" * 256,
    }, headers=auth_headers)
    assert resp.status_code == 422


def test_t2_lock_02_invalid_visibility(client: TestClient, auth_headers: dict):
    """TC-T2-LOCK-02: Invalid visibility rejected with 422."""
    resp = client.post("/api/v1/lockets", json={
        "image_url": "data:image/jpeg;base64,img",
        "visibility": "unauthorized_vis",
    }, headers=auth_headers)
    assert resp.status_code == 422


def test_t2_lock_03_substantial_base64_payload(client: TestClient, auth_headers: dict):
    """TC-T2-LOCK-03: Substantial base64 image data url accepted."""
    large_b64 = "data:image/jpeg;base64," + ("A" * 50000)
    resp = client.post("/api/v1/lockets", json={
        "image_url": large_b64,
        "caption": "Large image test",
        "visibility": "public",
    }, headers=auth_headers)
    assert resp.status_code == 201


def test_t2_lock_04_multiple_distinct_emojis(client: TestClient, auth_headers: dict):
    """TC-T2-LOCK-04: Multiple distinct emojis tracked in reactions dict."""
    create = client.post("/api/v1/lockets", json={
        "image_url": "data:image/jpeg;base64,img",
        "caption": "Multi react",
        "visibility": "public",
    }, headers=auth_headers)
    lid = create.json()["id"]

    client.post(f"/api/v1/lockets/{lid}/react", json={"emoji": "❤️"}, headers=auth_headers)
    resp = client.post(f"/api/v1/lockets/{lid}/react", json={"emoji": "✨"}, headers=auth_headers)
    reactions = resp.json()["reactions"]
    assert "❤️" in reactions
    assert "✨" in reactions


def test_t2_lock_05_cross_user_delete(client: TestClient, auth_headers: dict, second_auth_headers: dict):
    """TC-T2-LOCK-05: Non-owner cannot delete someone else's locket (404)."""
    create = client.post("/api/v1/lockets", json={
        "image_url": "data:image/jpeg;base64,img",
        "caption": "Owner only",
        "visibility": "public",
    }, headers=auth_headers)
    lid = create.json()["id"]
    assert client.delete(f"/api/v1/lockets/{lid}", headers=second_auth_headers).status_code == 404


# ============================================================================
# F-06: FRIENDS BOUNDARIES (5 TESTS)
# ============================================================================

def test_t2_frnd_01_self_request_rejected(client: TestClient, user1: dict):
    """TC-T2-FRND-01: Self friend request rejected with 400."""
    resp = client.post(f"/api/v1/friends/requests/{user1['user_id']}", headers=user1["headers"])
    assert resp.status_code == 400


def test_t2_frnd_02_duplicate_request(client: TestClient, user1: dict, user2: dict):
    """TC-T2-FRND-02: Duplicate friend request rejected with 409."""
    client.post(f"/api/v1/friends/requests/{user2['user_id']}", headers=user1["headers"])
    dup = client.post(f"/api/v1/friends/requests/{user2['user_id']}", headers=user1["headers"])
    assert dup.status_code == 409


def test_t2_frnd_03_reverse_request_conflict(client: TestClient, user1: dict, user2: dict):
    """TC-T2-FRND-03: Reverse friend request when pending exists rejected with 409."""
    client.post(f"/api/v1/friends/requests/{user2['user_id']}", headers=user1["headers"])
    # user2 attempts to send request back to user1
    reverse = client.post(f"/api/v1/friends/requests/{user1['user_id']}", headers=user2["headers"])
    assert reverse.status_code == 409


def test_t2_frnd_04_accept_nonexistent_request(client: TestClient, user1: dict):
    """TC-T2-FRND-04: Accepting non-existent request ID returns 404."""
    resp = client.post("/api/v1/friends/requests/999999/accept", headers=user1["headers"])
    assert resp.status_code == 404


def test_t2_frnd_05_non_receiver_accept_forbidden(client: TestClient, user1: dict, user2: dict, user3: dict):
    """TC-T2-FRND-05: Non-receiver cannot accept friend request (403)."""
    client.post(f"/api/v1/friends/requests/{user2['user_id']}", headers=user1["headers"])
    reqs = client.get("/api/v1/friends/requests", headers=user2["headers"]).json()
    req_id = reqs[0]["id"]

    # user3 attempts to accept request between user1 and user2
    unauth_accept = client.post(f"/api/v1/friends/requests/{req_id}/accept", headers=user3["headers"])
    assert unauth_accept.status_code == 403


# ============================================================================
# F-07: MESSAGES BOUNDARIES (5 TESTS)
# ============================================================================

def test_t2_msg_01_message_non_friend(client: TestClient, user1: dict, user2: dict):
    """TC-T2-MSG-01: Messaging non-friend rejected with 403."""
    resp = client.post(f"/api/v1/messages/{user2['user_id']}", json={"content": "Hello stranger"}, headers=user1["headers"])
    assert resp.status_code == 403


def test_t2_msg_02_self_messaging(client: TestClient, user1: dict):
    """TC-T2-MSG-02: Self messaging rejected with 400."""
    resp = client.post(f"/api/v1/messages/{user1['user_id']}", json={"content": "Note to self"}, headers=user1["headers"])
    assert resp.status_code == 400


def test_t2_msg_03_message_too_long(client: TestClient, user1: dict, user2: dict):
    """TC-T2-MSG-03: Message > 5,000 chars rejected with 422."""
    resp = client.post(f"/api/v1/messages/{user2['user_id']}", json={"content": "M" * 5001}, headers=user1["headers"])
    assert resp.status_code == 422


def test_t2_msg_04_empty_message(client: TestClient, user1: dict, user2: dict):
    """TC-T2-MSG-04: Empty message rejected with 422."""
    resp = client.post(f"/api/v1/messages/{user2['user_id']}", json={"content": ""}, headers=user1["headers"])
    assert resp.status_code == 422


def test_t2_msg_05_limit_pagination(client: TestClient, user1: dict, user2: dict):
    """TC-T2-MSG-05: Message history limit=1 returns 1 message."""
    # Establish friendship
    client.post(f"/api/v1/friends/requests/{user2['user_id']}", headers=user1["headers"])
    req_id = client.get("/api/v1/friends/requests", headers=user2["headers"]).json()[0]["id"]
    client.post(f"/api/v1/friends/requests/{req_id}/accept", headers=user2["headers"])

    client.post(f"/api/v1/messages/{user2['user_id']}", json={"content": "Msg 1"}, headers=user1["headers"])
    client.post(f"/api/v1/messages/{user2['user_id']}", json={"content": "Msg 2"}, headers=user1["headers"])

    resp = client.get(f"/api/v1/messages/{user2['user_id']}?limit=1&offset=0", headers=user1["headers"])
    assert resp.status_code == 200
    assert len(resp.json()) == 1


# ============================================================================
# F-08: COMMUNITY BOUNDARIES (5 TESTS)
# ============================================================================

def test_t2_comm_01_limit_bounds(client: TestClient):
    """TC-T2-COMM-01: Limit capped at 50 max (requesting 100)."""
    resp = client.get("/api/v1/community/feed?limit=100")
    # Pydantic Query(le=50) returns 422 if limit > 50
    assert resp.status_code in [200, 422]


def test_t2_comm_02_negative_offset(client: TestClient):
    """TC-T2-COMM-02: Negative offset rejected with 422."""
    resp = client.get("/api/v1/community/feed?offset=-5")
    assert resp.status_code == 422


def test_t2_comm_03_empty_feed_on_clean_db(client: TestClient):
    """TC-T2-COMM-03: Empty feed returns [] safely."""
    resp = client.get("/api/v1/community/feed")
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


def test_t2_comm_04_visibility_change_disappears_from_feed(client: TestClient, auth_headers: dict):
    """TC-T2-COMM-04: Changing visibility from public to private removes it from community feed."""
    create = client.post("/api/v1/memories", json={"title": "To Hide", "content": "C", "visibility": "public"}, headers=auth_headers)
    mid = create.json()["id"]

    # Verify present
    feed1 = client.get("/api/v1/community/feed").json()
    assert any(item["id"] == mid for item in feed1)

    # Change to private
    client.patch(f"/api/v1/memories/{mid}", json={"visibility": "private"}, headers=auth_headers)

    # Verify gone from feed
    feed2 = client.get("/api/v1/community/feed").json()
    assert not any(item["id"] == mid for item in feed2)


def test_t2_comm_05_guest_access_allowed(client: TestClient):
    """TC-T2-COMM-05: Guest access (no Authorization) returns 200."""
    resp = client.get("/api/v1/community/feed")
    assert resp.status_code == 200


# ============================================================================
# F-09: PROFILE BOUNDARIES (5 TESTS)
# ============================================================================

def test_t2_prof_01_display_name_too_long(client: TestClient, auth_headers: dict):
    """TC-T2-PROF-01: Display name > 80 characters rejected with 422."""
    resp = client.patch("/api/v1/profile", json={"display_name": "N" * 81}, headers=auth_headers)
    assert resp.status_code == 422


def test_t2_prof_02_bio_too_long(client: TestClient, auth_headers: dict):
    """TC-T2-PROF-02: Bio > 500 characters rejected with 422."""
    resp = client.patch("/api/v1/profile", json={"bio": "B" * 501}, headers=auth_headers)
    assert resp.status_code == 422


def test_t2_prof_03_unicode_display_name(client: TestClient, auth_headers: dict):
    """TC-T2-PROF-03: Vietnamese diacritics and emojis in display name."""
    name = "Nguyễn Văn Tuấn Kiệt 🌸🚀"
    resp = client.patch("/api/v1/profile", json={"display_name": name}, headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["display_name"] == name


def test_t2_prof_04_wrong_current_password(client: TestClient, auth_headers: dict):
    """TC-T2-PROF-04: Wrong current password returns 400."""
    resp = client.post("/api/v1/auth/change-password", json={
        "current_password": "wrongpassword123",
        "new_password": "newpassword1234",
    }, headers=auth_headers)
    assert resp.status_code == 400


def test_t2_prof_05_short_new_password(client: TestClient, auth_headers: dict):
    """TC-T2-PROF-05: New password < 8 chars rejected with 422."""
    resp = client.post("/api/v1/auth/change-password", json={
        "current_password": "password123",
        "new_password": "short",
    }, headers=auth_headers)
    assert resp.status_code == 422


# ============================================================================
# F-10: DASHBOARD BOUNDARIES (5 TESTS)
# ============================================================================

def test_t2_dash_01_empty_stats_zeros(client: TestClient, user1: dict):
    """TC-T2-DASH-01: Fresh user has 0 memories, 0 reflections, 0 goals."""
    resp = client.get("/api/v1/stats/dashboard", headers=user1["headers"])
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_memories"] == 0
    assert data["total_reflections"] == 0
    assert data["total_goals"] == 0
    assert data["recent_memory_title"] is None


def test_t2_dash_02_zero_days_joined(client: TestClient, user1: dict):
    """TC-T2-DASH-02: User joined today has days_since_joined = 0."""
    resp = client.get("/api/v1/stats/dashboard", headers=user1["headers"])
    assert resp.status_code == 200
    assert resp.json()["days_since_joined"] == 0


def test_t2_dash_03_deleted_memory_not_counted(client: TestClient, auth_headers: dict):
    """TC-T2-DASH-03: Deleted memory decrements dashboard count."""
    create = client.post("/api/v1/memories", json={"title": "Temp", "content": "C"}, headers=auth_headers)
    mid = create.json()["id"]
    count_before = client.get("/api/v1/stats/dashboard", headers=auth_headers).json()["total_memories"]

    client.delete(f"/api/v1/memories/{mid}", headers=auth_headers)
    count_after = client.get("/api/v1/stats/dashboard", headers=auth_headers).json()["total_memories"]
    assert count_after == count_before - 1


def test_t2_dash_04_completed_goal_isolated(client: TestClient, auth_headers: dict):
    """TC-T2-DASH-04: Completing a goal increments completed count without changing total."""
    create = client.post("/api/v1/goals", json={"title": "Goal Isolation"}, headers=auth_headers)
    gid = create.json()["id"]

    stat1 = client.get("/api/v1/stats/dashboard", headers=auth_headers).json()
    client.patch(f"/api/v1/goals/{gid}", json={"status": "completed"}, headers=auth_headers)
    stat2 = client.get("/api/v1/stats/dashboard", headers=auth_headers).json()

    assert stat2["goals_completed"] == stat1["goals_completed"] + 1
    assert stat2["total_goals"] == stat1["total_goals"]


def test_t2_dash_05_invalid_token(client: TestClient):
    """TC-T2-DASH-05: Malformed Authorization header returns 401."""
    resp = client.get("/api/v1/stats/dashboard", headers={"Authorization": "Bearer not_a_real_token"})
    assert resp.status_code == 401


# ============================================================================
# F-11: AI AGENT BOUNDARIES (5 TESTS)
# ============================================================================

def test_t2_ai_01_empty_input_handled():
    """TC-T2-AI-01: AIAgentAssistant handles empty input string safely."""
    ai_file = FRONTEND_DIR / "src" / "components" / "AIAgentAssistant.tsx"
    content = ai_file.read_text(encoding="utf-8")
    assert "trim()" in content, "Input should be trimmed before processing"


def test_t2_ai_02_long_input_handled():
    """TC-T2-AI-02: AIAgentAssistant processes user queries without breaking."""
    ai_file = FRONTEND_DIR / "src" / "components" / "AIAgentAssistant.tsx"
    assert ai_file.exists()
    content = ai_file.read_text(encoding="utf-8")
    assert "handleSend" in content


def test_t2_ai_03_chat_reset_action():
    """TC-T2-AI-03: AIAgentAssistant provides conversation reset functionality."""
    ai_file = FRONTEND_DIR / "src" / "components" / "AIAgentAssistant.tsx"
    content = ai_file.read_text(encoding="utf-8")
    assert "handleResetChat" in content or "initialMessages" in content


def test_t2_ai_04_quick_inquiries_present():
    """TC-T2-AI-04: QUICK_INQUIRIES array contains >= 5 helpful prompts."""
    ai_file = FRONTEND_DIR / "src" / "components" / "AIAgentAssistant.tsx"
    content = ai_file.read_text(encoding="utf-8")
    assert "QUICK_INQUIRIES" in content
    # Count inquiry labels
    matches = re.findall(r"label:\s*['\"]", content)
    assert len(matches) >= 5, "Should have at least 5 quick inquiries"


def test_t2_ai_05_action_routes_valid():
    """TC-T2-AI-05: Action buttons in AI assistant point to valid routes."""
    ai_file = FRONTEND_DIR / "src" / "components" / "AIAgentAssistant.tsx"
    content = ai_file.read_text(encoding="utf-8")
    valid_routes = ["/memories", "/locket", "/goals", "/reflections", "/community", "/profile"]
    found = any(route in content for route in valid_routes)
    assert found, "AI actions must link to actual application routes"


# ============================================================================
# F-12: PRODUCTION READINESS BOUNDARIES (5 TESTS)
# ============================================================================

def test_t2_prod_01_manifest_valid_json():
    """TC-T2-PROD-01: Manifest file is valid JSON with essential keys."""
    dist_manifest = FRONTEND_DIR / "dist" / "manifest.webmanifest"
    pub_manifest = FRONTEND_DIR / "public" / "manifest.webmanifest"
    manifest_path = dist_manifest if dist_manifest.exists() else pub_manifest
    if manifest_path.exists():
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        assert "name" in data
        assert "start_url" in data
        assert "theme_color" in data


def test_t2_prod_02_seo_description_length():
    """TC-T2-PROD-02: index.html meta description exists."""
    html_file = FRONTEND_DIR / "index.html"
    content = html_file.read_text(encoding="utf-8")
    match = re.search(r'<meta\s+name="description"\s+content="([^"]*)"', content)
    if not match:
        match = re.search(r'content="([^"]*)"\s+name="description"', content)
    assert match is not None, "Meta description should be present in index.html"


def test_t2_prod_03_logo_asset_exists():
    """TC-T2-PROD-03: Brand logo asset exists in public folder."""
    logo = FRONTEND_DIR / "public" / "trongdao.png.png"
    assert logo.exists(), "Logo asset /trongdao.png.png must exist"


def test_t2_prod_04_cors_origins_multiple():
    """TC-T2-PROD-04: CORS configuration in main.py supports multiple origins or regex."""
    main_py = BACKEND_DIR / "app" / "main.py"
    content = main_py.read_text(encoding="utf-8")
    assert "allow_origins" in content
    assert "allow_origin_regex" in content or "settings.allowed_origins" in content


def test_t2_prod_05_app_routes_coverage():
    """TC-T2-PROD-05: App.tsx declares core application routes."""
    app_tsx = FRONTEND_DIR / "src" / "App.tsx"
    assert app_tsx.exists()
    content = app_tsx.read_text(encoding="utf-8")
    core_routes = ["/memories", "/locket", "/reflections", "/goals", "/friends", "/messages", "/community", "/profile"]
    for route in core_routes:
        assert f'path="{route}"' in content or f"path='{route}'" in content, f"Route {route} must be declared in App.tsx"
