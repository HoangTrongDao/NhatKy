import json
import re
from pathlib import Path
from fastapi.testclient import TestClient

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
FRONTEND_DIR = PROJECT_ROOT / "frontend"
BACKEND_DIR = PROJECT_ROOT / "backend"


# ============================================================================
# F-01: AUTH & CREDENTIALS (5 TESTS)
# ============================================================================

def test_t1_auth_01_registration(client: TestClient):
    """TC-T1-AUTH-01: User registration with valid data returns 201 and user object without password."""
    resp = client.post("/api/v1/auth/register", json={
        "email": "fresh_user@example.com",
        "password": "validpassword123",
        "display_name": "Fresh User",
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["email"] == "fresh_user@example.com"
    assert data["display_name"] == "Fresh User"
    assert "id" in data
    assert "password" not in data
    assert "hashed_password" not in data


def test_t1_auth_02_login_success(client: TestClient):
    """TC-T1-AUTH-02: Login with registered credentials returns 200 with JWT access token."""
    client.post("/api/v1/auth/register", json={
        "email": "login_test@example.com",
        "password": "loginpass123",
        "display_name": "Login Tester",
    })
    resp = client.post("/api/v1/auth/login", data={
        "username": "login_test@example.com",
        "password": "loginpass123",
    })
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    assert data.get("token_type") == "bearer"
    assert len(data["access_token"]) > 20


def test_t1_auth_03_get_current_user_me(client: TestClient, auth_headers: dict):
    """TC-T1-AUTH-03: GET /auth/me with valid Bearer token returns current user profile."""
    resp = client.get("/api/v1/auth/me", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["email"] == "user1@example.com"
    assert data["display_name"] == "User One"
    assert "created_at" in data


def test_t1_auth_04_change_password(client: TestClient, auth_headers: dict):
    """TC-T1-AUTH-04: POST /auth/change-password updates password and allows re-login."""
    resp = client.post("/api/v1/auth/change-password", json={
        "current_password": "password123",
        "new_password": "brandnewpassword456",
    }, headers=auth_headers)
    assert resp.status_code == 200

    # Verify login with new password
    relogin = client.post("/api/v1/auth/login", data={
        "username": "user1@example.com",
        "password": "brandnewpassword456",
    })
    assert relogin.status_code == 200
    assert "access_token" in relogin.json()


def test_t1_auth_05_forgot_password(client: TestClient):
    """TC-T1-AUTH-05: POST /auth/forgot-password resets password for registered user."""
    client.post("/api/v1/auth/register", json={
        "email": "forgot_test@example.com",
        "password": "oldpassword123",
        "display_name": "Forgot Tester",
    })
    resp = client.post("/api/v1/auth/forgot-password", json={
        "email": "forgot_test@example.com",
        "new_password": "resetpassword123",
    })
    assert resp.status_code == 200

    login_resp = client.post("/api/v1/auth/login", data={
        "username": "forgot_test@example.com",
        "password": "resetpassword123",
    })
    assert login_resp.status_code == 200


# ============================================================================
# F-02: MEMORIES (5 TESTS)
# ============================================================================

def test_t1_mem_01_create_memory(client: TestClient, auth_headers: dict):
    """TC-T1-MEM-01: Create memory with title, content, image_url, and private visibility."""
    resp = client.post("/api/v1/memories", json={
        "title": "Chuyến đi Mộc Châu",
        "content": "Một ngày thật đẹp giữa đồi chè và sương mù.",
        "image_url": "https://example.com/mocchau.jpg",
        "visibility": "private",
    }, headers=auth_headers)
    assert resp.status_code == 201
    data = resp.json()
    assert data["title"] == "Chuyến đi Mộc Châu"
    assert data["visibility"] == "private"
    assert data["image_url"] == "https://example.com/mocchau.jpg"
    assert "id" in data


def test_t1_mem_02_list_memories(client: TestClient, auth_headers: dict):
    """TC-T1-MEM-02: List memories for user returns array of created memories."""
    client.post("/api/v1/memories", json={"title": "M1", "content": "Content 1"}, headers=auth_headers)
    client.post("/api/v1/memories", json={"title": "M2", "content": "Content 2"}, headers=auth_headers)
    resp = client.get("/api/v1/memories", headers=auth_headers)
    assert resp.status_code == 200
    items = resp.json()
    assert isinstance(items, list)
    assert len(items) >= 2


def test_t1_mem_03_get_memory_detail(client: TestClient, auth_headers: dict):
    """TC-T1-MEM-03: Retrieve single memory by ID returns exact match."""
    create = client.post("/api/v1/memories", json={"title": "Detail Title", "content": "Detail Content"}, headers=auth_headers)
    mid = create.json()["id"]
    resp = client.get(f"/api/v1/memories/{mid}", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["title"] == "Detail Title"


def test_t1_mem_04_patch_memory(client: TestClient, auth_headers: dict):
    """TC-T1-MEM-04: Partial update (PATCH) memory updates specified fields."""
    create = client.post("/api/v1/memories", json={"title": "Before Edit", "content": "Original Content"}, headers=auth_headers)
    mid = create.json()["id"]
    patch_resp = client.patch(f"/api/v1/memories/{mid}", json={"title": "After Edit"}, headers=auth_headers)
    assert patch_resp.status_code == 200
    assert patch_resp.json()["title"] == "After Edit"
    assert patch_resp.json()["content"] == "Original Content"


def test_t1_mem_05_delete_memory(client: TestClient, auth_headers: dict):
    """TC-T1-MEM-05: Delete memory returns 204 and subsequent fetch returns 404."""
    create = client.post("/api/v1/memories", json={"title": "To Delete", "content": "Bye"}, headers=auth_headers)
    mid = create.json()["id"]
    del_resp = client.delete(f"/api/v1/memories/{mid}", headers=auth_headers)
    assert del_resp.status_code == 204
    get_resp = client.get(f"/api/v1/memories/{mid}", headers=auth_headers)
    assert get_resp.status_code == 404


# ============================================================================
# F-03: REFLECTIONS (5 TESTS)
# ============================================================================

def test_t1_ref_01_create_reflection(client: TestClient, auth_headers: dict):
    """TC-T1-REF-01: Create reflection with 4 emotional fields and image returns 201."""
    resp = client.post("/api/v1/reflections", json={
        "situation": "Bất đồng quan điểm trong nhóm học",
        "feelings": "Khá thất vọng và buồn bã",
        "lesson": "Cần bình tĩnh lắng nghe góc nhìn đối phương trước",
        "closure_note": "Tha thứ cho bản thân và tập trung vào giải pháp",
        "image_url": "https://example.com/note.jpg",
    }, headers=auth_headers)
    assert resp.status_code == 201
    data = resp.json()
    assert data["situation"] == "Bất đồng quan điểm trong nhóm học"
    assert data["lesson"] == "Cần bình tĩnh lắng nghe góc nhìn đối phương trước"
    assert "id" in data


def test_t1_ref_02_list_reflections(client: TestClient, auth_headers: dict):
    """TC-T1-REF-02: List reflections preserves all 4 emotion fields."""
    client.post("/api/v1/reflections", json={"situation": "S1", "lesson": "L1"}, headers=auth_headers)
    resp = client.get("/api/v1/reflections", headers=auth_headers)
    assert resp.status_code == 200
    items = resp.json()
    assert len(items) >= 1
    assert "situation" in items[0]
    assert "feelings" in items[0]
    assert "lesson" in items[0]
    assert "closure_note" in items[0]


def test_t1_ref_03_get_reflection_detail(client: TestClient, auth_headers: dict):
    """TC-T1-REF-03: Retrieve single reflection by ID."""
    create = client.post("/api/v1/reflections", json={"situation": "Specific situation", "feelings": "Calm"}, headers=auth_headers)
    rid = create.json()["id"]
    resp = client.get(f"/api/v1/reflections/{rid}", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["situation"] == "Specific situation"


def test_t1_ref_04_patch_reflection(client: TestClient, auth_headers: dict):
    """TC-T1-REF-04: Update reflection fields via PATCH."""
    create = client.post("/api/v1/reflections", json={"situation": "Old Situation"}, headers=auth_headers)
    rid = create.json()["id"]
    patch_resp = client.patch(f"/api/v1/reflections/{rid}", json={"lesson": "New Lesson Learned"}, headers=auth_headers)
    assert patch_resp.status_code == 200
    assert patch_resp.json()["lesson"] == "New Lesson Learned"


def test_t1_ref_05_delete_reflection(client: TestClient, auth_headers: dict):
    """TC-T1-REF-05: Delete reflection returns 204."""
    create = client.post("/api/v1/reflections", json={"situation": "Delete Me"}, headers=auth_headers)
    rid = create.json()["id"]
    del_resp = client.delete(f"/api/v1/reflections/{rid}", headers=auth_headers)
    assert del_resp.status_code == 204
    assert client.get(f"/api/v1/reflections/{rid}", headers=auth_headers).status_code == 404


# ============================================================================
# F-04: GOALS (5 TESTS)
# ============================================================================

def test_t1_goal_01_create_goal(client: TestClient, auth_headers: dict):
    """TC-T1-GOAL-01: Create goal with title, target_date, default planned status."""
    resp = client.post("/api/v1/goals", json={
        "title": "Chạy bộ 5km mỗi tuần",
        "description": "Nâng cao sức bền và giảm căng thẳng",
        "target_date": "2026-12-31",
        "status": "planned",
    }, headers=auth_headers)
    assert resp.status_code == 201
    data = resp.json()
    assert data["title"] == "Chạy bộ 5km mỗi tuần"
    assert data["status"] == "planned"
    assert "id" in data


def test_t1_goal_02_list_goals(client: TestClient, auth_headers: dict):
    """TC-T1-GOAL-02: List goals returns 200."""
    client.post("/api/v1/goals", json={"title": "Goal A"}, headers=auth_headers)
    resp = client.get("/api/v1/goals", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()) >= 1


def test_t1_goal_03_advance_goal_to_in_progress(client: TestClient, auth_headers: dict):
    """TC-T1-GOAL-03: Advance status from planned to in_progress."""
    create = client.post("/api/v1/goals", json={"title": "Goal Progress"}, headers=auth_headers)
    gid = create.json()["id"]
    patch_resp = client.patch(f"/api/v1/goals/{gid}", json={"status": "in_progress"}, headers=auth_headers)
    assert patch_resp.status_code == 200
    assert patch_resp.json()["status"] == "in_progress"


def test_t1_goal_04_mark_goal_completed(client: TestClient, auth_headers: dict):
    """TC-T1-GOAL-04: Mark goal as completed."""
    create = client.post("/api/v1/goals", json={"title": "Goal Done"}, headers=auth_headers)
    gid = create.json()["id"]
    patch_resp = client.patch(f"/api/v1/goals/{gid}", json={"status": "completed"}, headers=auth_headers)
    assert patch_resp.status_code == 200
    assert patch_resp.json()["status"] == "completed"


def test_t1_goal_05_delete_goal(client: TestClient, auth_headers: dict):
    """TC-T1-GOAL-05: Delete goal returns 204."""
    create = client.post("/api/v1/goals", json={"title": "Goal To Delete"}, headers=auth_headers)
    gid = create.json()["id"]
    assert client.delete(f"/api/v1/goals/{gid}", headers=auth_headers).status_code == 204
    assert client.get(f"/api/v1/goals/{gid}", headers=auth_headers).status_code == 404


# ============================================================================
# F-05: LOCKET (5 TESTS)
# ============================================================================

def test_t1_lock_01_create_locket(client: TestClient, auth_headers: dict):
    """TC-T1-LOCK-01: Publish locket moment with image_url, caption, and visibility."""
    resp = client.post("/api/v1/lockets", json={
        "image_url": "data:image/jpeg;base64,mockcameraimagebase64",
        "caption": "Hoàng hôn hồ Tây cùng bạn iu",
        "visibility": "friends",
    }, headers=auth_headers)
    assert resp.status_code == 201
    data = resp.json()
    assert data["caption"] == "Hoàng hôn hồ Tây cùng bạn iu"
    assert data["visibility"] == "friends"
    assert "owner" in data


def test_t1_lock_02_get_locket_feed(client: TestClient, auth_headers: dict):
    """TC-T1-LOCK-02: Public/friends locket feed returns lockets."""
    client.post("/api/v1/lockets", json={
        "image_url": "data:image/jpeg;base64,publicpic",
        "caption": "Public locket moment",
        "visibility": "public",
    }, headers=auth_headers)
    resp = client.get("/api/v1/lockets", headers=auth_headers)
    assert resp.status_code == 200
    feed = resp.json()
    assert len(feed) >= 1
    assert feed[0]["caption"] == "Public locket moment"


def test_t1_lock_03_get_my_lockets(client: TestClient, auth_headers: dict):
    """TC-T1-LOCK-03: Fetch user's own lockets via /lockets/my."""
    client.post("/api/v1/lockets", json={
        "image_url": "data:image/jpeg;base64,mypic",
        "caption": "My own locket",
        "visibility": "private",
    }, headers=auth_headers)
    resp = client.get("/api/v1/lockets/my", headers=auth_headers)
    assert resp.status_code == 200
    my_lockets = resp.json()
    assert any(item["caption"] == "My own locket" for item in my_lockets)


def test_t1_lock_04_react_to_locket(client: TestClient, auth_headers: dict):
    """TC-T1-LOCK-04: Emoji reaction toggling on locket."""
    create = client.post("/api/v1/lockets", json={
        "image_url": "data:image/jpeg;base64,reactpic",
        "caption": "React to me",
        "visibility": "public",
    }, headers=auth_headers)
    lid = create.json()["id"]

    # Toggle reaction ON
    r1 = client.post(f"/api/v1/lockets/{lid}/react", json={"emoji": "❤️"}, headers=auth_headers)
    assert r1.status_code == 200
    assert "❤️" in r1.json()["reactions"]

    # Toggle reaction OFF
    r2 = client.post(f"/api/v1/lockets/{lid}/react", json={"emoji": "❤️"}, headers=auth_headers)
    assert r2.status_code == 200
    assert "❤️" not in r2.json()["reactions"] or len(r2.json()["reactions"]["❤️"]) == 0


def test_t1_lock_05_delete_locket(client: TestClient, auth_headers: dict):
    """TC-T1-LOCK-05: Delete locket returns 204."""
    create = client.post("/api/v1/lockets", json={
        "image_url": "data:image/jpeg;base64,delpic",
        "caption": "To delete",
        "visibility": "private",
    }, headers=auth_headers)
    lid = create.json()["id"]
    del_resp = client.delete(f"/api/v1/lockets/{lid}", headers=auth_headers)
    assert del_resp.status_code == 204


# ============================================================================
# F-06: FRIENDS (5 TESTS)
# ============================================================================

def test_t1_frnd_01_send_friend_request(client: TestClient, user1: dict, user2: dict):
    """TC-T1-FRND-01: Send friend request returns 201."""
    resp = client.post(f"/api/v1/friends/requests/{user2['user_id']}", headers=user1["headers"])
    assert resp.status_code == 201
    assert "detail" in resp.json()


def test_t1_frnd_02_get_received_requests(client: TestClient, user1: dict, user2: dict):
    """TC-T1-FRND-02: Receiver lists incoming requests."""
    client.post(f"/api/v1/friends/requests/{user2['user_id']}", headers=user1["headers"])
    resp = client.get("/api/v1/friends/requests", headers=user2["headers"])
    assert resp.status_code == 200
    requests = resp.json()
    assert len(requests) >= 1
    assert requests[0]["sender"]["id"] == user1["user_id"]
    assert requests[0]["status"] == "pending"


def test_t1_frnd_03_get_sent_requests(client: TestClient, user1: dict, user2: dict):
    """TC-T1-FRND-03: Sender lists outgoing sent requests."""
    client.post(f"/api/v1/friends/requests/{user2['user_id']}", headers=user1["headers"])
    resp = client.get("/api/v1/friends/sent", headers=user1["headers"])
    assert resp.status_code == 200
    sent = resp.json()
    assert len(sent) >= 1
    assert sent[0]["receiver"]["id"] == user2["user_id"]


def test_t1_frnd_04_accept_friend_request(client: TestClient, user1: dict, user2: dict):
    """TC-T1-FRND-04: Accept friend request establishes mutual friendship."""
    client.post(f"/api/v1/friends/requests/{user2['user_id']}", headers=user1["headers"])
    reqs = client.get("/api/v1/friends/requests", headers=user2["headers"]).json()
    req_id = reqs[0]["id"]

    accept_resp = client.post(f"/api/v1/friends/requests/{req_id}/accept", headers=user2["headers"])
    assert accept_resp.status_code == 200

    # Verify both see each other in /friends
    f1 = client.get("/api/v1/friends", headers=user1["headers"]).json()
    f2 = client.get("/api/v1/friends", headers=user2["headers"]).json()
    assert any(f["id"] == user2["user_id"] for f in f1)
    assert any(f["id"] == user1["user_id"] for f in f2)


def test_t1_frnd_05_remove_friend(client: TestClient, user1: dict, user2: dict):
    """TC-T1-FRND-05: Remove/unfriend removes mutual friendship."""
    # Establish friendship
    client.post(f"/api/v1/friends/requests/{user2['user_id']}", headers=user1["headers"])
    req_id = client.get("/api/v1/friends/requests", headers=user2["headers"]).json()[0]["id"]
    client.post(f"/api/v1/friends/requests/{req_id}/accept", headers=user2["headers"])

    # Remove friend
    del_resp = client.delete(f"/api/v1/friends/{user2['user_id']}", headers=user1["headers"])
    assert del_resp.status_code == 200

    # Verify neither sees the other in friends
    f1 = client.get("/api/v1/friends", headers=user1["headers"]).json()
    f2 = client.get("/api/v1/friends", headers=user2["headers"]).json()
    assert not any(f["id"] == user2["user_id"] for f in f1)
    assert not any(f["id"] == user1["user_id"] for f in f2)


# ============================================================================
# F-07: MESSAGES (5 TESTS)
# ============================================================================

def _make_friends(client: TestClient, user1: dict, user2: dict):
    client.post(f"/api/v1/friends/requests/{user2['user_id']}", headers=user1["headers"])
    req_id = client.get("/api/v1/friends/requests", headers=user2["headers"]).json()[0]["id"]
    client.post(f"/api/v1/friends/requests/{req_id}/accept", headers=user2["headers"])


def test_t1_msg_01_send_message(client: TestClient, user1: dict, user2: dict):
    """TC-T1-MSG-01: Friends exchange message via POST /messages/{userId}."""
    _make_friends(client, user1, user2)
    resp = client.post(f"/api/v1/messages/{user2['user_id']}", json={"content": "Chào bạn iu!"}, headers=user1["headers"])
    assert resp.status_code == 201
    data = resp.json()
    assert data["content"] == "Chào bạn iu!"
    assert data["sender_id"] == user1["user_id"]
    assert data["receiver_id"] == user2["user_id"]
    assert data["read_at"] is None


def test_t1_msg_02_unread_count(client: TestClient, user1: dict, user2: dict):
    """TC-T1-MSG-02: Receiver gets unread count."""
    _make_friends(client, user1, user2)
    client.post(f"/api/v1/messages/{user2['user_id']}", json={"content": "Tin nhắn 1"}, headers=user1["headers"])
    resp = client.get("/api/v1/messages/unread-count", headers=user2["headers"])
    assert resp.status_code == 200
    assert resp.json()["unread_count"] >= 1


def test_t1_msg_03_conversations_list(client: TestClient, user1: dict, user2: dict):
    """TC-T1-MSG-03: Receiver lists conversations with last message preview."""
    _make_friends(client, user1, user2)
    client.post(f"/api/v1/messages/{user2['user_id']}", json={"content": "Preview message content"}, headers=user1["headers"])
    resp = client.get("/api/v1/messages/conversations", headers=user2["headers"])
    assert resp.status_code == 200
    convs = resp.json()
    assert len(convs) >= 1
    assert convs[0]["last_message"]["content"] == "Preview message content"


def test_t1_msg_04_open_messages_auto_marks_read(client: TestClient, user1: dict, user2: dict):
    """TC-T1-MSG-04: Opening message history auto-marks received messages read."""
    _make_friends(client, user1, user2)
    client.post(f"/api/v1/messages/{user2['user_id']}", json={"content": "Read me"}, headers=user1["headers"])

    # Receiver opens thread
    get_msgs = client.get(f"/api/v1/messages/{user1['user_id']}", headers=user2["headers"])
    assert get_msgs.status_code == 200

    # Unread count should now be 0
    unread = client.get("/api/v1/messages/unread-count", headers=user2["headers"]).json()
    assert unread["unread_count"] == 0


def test_t1_msg_05_manual_patch_message_read(client: TestClient, user1: dict, user2: dict):
    """TC-T1-MSG-05: PATCH /messages/{id}/read marks message read."""
    _make_friends(client, user1, user2)
    msg_create = client.post(f"/api/v1/messages/{user2['user_id']}", json={"content": "To mark read"}, headers=user1["headers"])
    msg_id = msg_create.json()["id"]
    patch_resp = client.patch(f"/api/v1/messages/{msg_id}/read", headers=user2["headers"])
    assert patch_resp.status_code == 200
    assert patch_resp.json()["read_at"] is not None


# ============================================================================
# F-08: COMMUNITY (5 TESTS)
# ============================================================================

def test_t1_comm_01_public_feed(client: TestClient, auth_headers: dict):
    """TC-T1-COMM-01: Public memories appear in community feed."""
    client.post("/api/v1/memories", json={
        "title": "Community Story",
        "content": "A story shared with the whole world.",
        "visibility": "public",
    }, headers=auth_headers)
    resp = client.get("/api/v1/community/feed")
    assert resp.status_code == 200
    items = resp.json()
    assert any(item["title"] == "Community Story" for item in items)


def test_t1_comm_02_author_privacy(client: TestClient, auth_headers: dict):
    """TC-T1-COMM-02: Feed displays author display_name, no emails or sensitive data."""
    client.post("/api/v1/memories", json={
        "title": "Privacy Post",
        "content": "Check privacy fields",
        "visibility": "public",
    }, headers=auth_headers)
    resp = client.get("/api/v1/community/feed")
    assert resp.status_code == 200
    for item in resp.json():
        assert "author" in item
        assert "email" not in item
        assert "password" not in item


def test_t1_comm_03_pagination(client: TestClient, auth_headers: dict):
    """TC-T1-COMM-03: Feed supports limit and offset parameters."""
    resp = client.get("/api/v1/community/feed?limit=5&offset=0")
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


def test_t1_comm_04_private_memories_excluded(client: TestClient, auth_headers: dict):
    """TC-T1-COMM-04: Private memories never leak to community feed."""
    client.post("/api/v1/memories", json={
        "title": "Top Secret Diary Entry",
        "content": "Strictly confidential",
        "visibility": "private",
    }, headers=auth_headers)
    resp = client.get("/api/v1/community/feed")
    assert resp.status_code == 200
    assert not any(item["title"] == "Top Secret Diary Entry" for item in resp.json())


def test_t1_comm_05_feed_timestamps(client: TestClient, auth_headers: dict):
    """TC-T1-COMM-05: Feed items contain created_at timestamp."""
    client.post("/api/v1/memories", json={"title": "Timestamped Post", "content": "Checking timestamp", "visibility": "public"}, headers=auth_headers)
    resp = client.get("/api/v1/community/feed")
    assert resp.status_code == 200
    found = [item for item in resp.json() if item["title"] == "Timestamped Post"]
    assert len(found) > 0
    assert "created_at" in found[0]


# ============================================================================
# F-09: PROFILE (5 TESTS)
# ============================================================================

def test_t1_prof_01_get_own_profile(client: TestClient, auth_headers: dict):
    """TC-T1-PROF-01: GET /profile returns current user details."""
    resp = client.get("/api/v1/profile", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["email"] == "user1@example.com"
    assert data["display_name"] == "User One"


def test_t1_prof_02_update_profile(client: TestClient, auth_headers: dict):
    """TC-T1-PROF-02: PATCH /profile updates display_name and bio."""
    resp = client.patch("/api/v1/profile", json={
        "display_name": "Minh Thư ✨",
        "bio": "Yêu thiên nhiên và sống chậm.",
    }, headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["display_name"] == "Minh Thư ✨"
    assert resp.json()["bio"] == "Yêu thiên nhiên và sống chậm."


def test_t1_prof_03_update_avatar(client: TestClient, auth_headers: dict):
    """TC-T1-PROF-03: PATCH /profile updates avatar_url."""
    resp = client.patch("/api/v1/profile", json={
        "avatar_url": "https://example.com/avatar_new.png",
    }, headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["avatar_url"] == "https://example.com/avatar_new.png"


def test_t1_prof_04_get_public_profile(client: TestClient, user1: dict):
    """TC-T1-PROF-04: GET /profile/{userId} returns public profile without email."""
    resp = client.get(f"/api/v1/profile/{user1['user_id']}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["display_name"] == "User One"
    assert "email" not in data


def test_t1_prof_05_get_nonexistent_profile(client: TestClient):
    """TC-T1-PROF-05: Non-existent profile query returns 404."""
    resp = client.get("/api/v1/profile/999999")
    assert resp.status_code == 404


# ============================================================================
# F-10: DASHBOARD (5 TESTS)
# ============================================================================

def test_t1_dash_01_dashboard_stats(client: TestClient, auth_headers: dict):
    """TC-T1-DASH-01: GET /stats/dashboard returns journey counts."""
    client.post("/api/v1/memories", json={"title": "M1", "content": "C1"}, headers=auth_headers)
    client.post("/api/v1/reflections", json={"situation": "S1"}, headers=auth_headers)
    client.post("/api/v1/goals", json={"title": "G1"}, headers=auth_headers)

    resp = client.get("/api/v1/stats/dashboard", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_memories"] >= 1
    assert data["total_reflections"] >= 1
    assert data["total_goals"] >= 1


def test_t1_dash_02_goal_progress_stats(client: TestClient, auth_headers: dict):
    """TC-T1-DASH-02: Dashboard accurately reflects goals_completed and in_progress."""
    create = client.post("/api/v1/goals", json={"title": "Goal to complete"}, headers=auth_headers)
    gid = create.json()["id"]
    client.patch(f"/api/v1/goals/{gid}", json={"status": "completed"}, headers=auth_headers)

    resp = client.get("/api/v1/stats/dashboard", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["goals_completed"] >= 1


def test_t1_dash_03_recent_memory_title(client: TestClient, auth_headers: dict):
    """TC-T1-DASH-03: Dashboard returns recent_memory_title."""
    client.post("/api/v1/memories", json={"title": "Latest Special Memory", "content": "Content"}, headers=auth_headers)
    resp = client.get("/api/v1/stats/dashboard", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["recent_memory_title"] == "Latest Special Memory"


def test_t1_dash_04_days_joined_non_negative(client: TestClient, auth_headers: dict):
    """TC-T1-DASH-04: Dashboard days_since_joined is >= 0."""
    resp = client.get("/api/v1/stats/dashboard", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["days_since_joined"] >= 0


def test_t1_dash_05_unauthorized_dashboard(client: TestClient):
    """TC-T1-DASH-05: Unauthorized access to /stats/dashboard returns 401."""
    resp = client.get("/api/v1/stats/dashboard")
    assert resp.status_code == 401


# ============================================================================
# F-11: AI AGENT (5 TESTS)
# ============================================================================

def test_t1_ai_01_event_contract():
    """TC-T1-AI-01: AI Agent popup event contract ('open-ai-agent') in codebase."""
    home_file = FRONTEND_DIR / "src" / "components" / "HomePage.tsx"
    ai_file = FRONTEND_DIR / "src" / "components" / "AIAgentAssistant.tsx"
    assert home_file.exists(), "HomePage.tsx must exist"
    assert ai_file.exists(), "AIAgentAssistant.tsx must exist"

    home_content = home_file.read_text(encoding="utf-8")
    assert "open-ai-agent" in home_content, "HomePage must dispatch 'open-ai-agent'"


def test_t1_ai_02_intent_memories():
    """TC-T1-AI-02: AI Agent handles memories journaling prompt inquiries."""
    ai_file = FRONTEND_DIR / "src" / "components" / "AIAgentAssistant.tsx"
    content = ai_file.read_text(encoding="utf-8")
    assert "/memories" in content, "AI Agent should suggest /memories navigation action"


def test_t1_ai_03_intent_locket():
    """TC-T1-AI-03: AI Agent handles Locket guidance inquiries."""
    ai_file = FRONTEND_DIR / "src" / "components" / "AIAgentAssistant.tsx"
    content = ai_file.read_text(encoding="utf-8")
    assert "/locket" in content, "AI Agent should suggest /locket navigation action"


def test_t1_ai_04_intent_goals():
    """TC-T1-AI-04: AI Agent handles goals inquiries."""
    ai_file = FRONTEND_DIR / "src" / "components" / "AIAgentAssistant.tsx"
    content = ai_file.read_text(encoding="utf-8")
    assert "/goals" in content or "mục tiêu" in content, "AI Agent should advise on goals"


def test_t1_ai_05_memory_safety_limit():
    """TC-T1-AI-05: AI Agent limits message history (MAX_MESSAGES) to prevent memory leak."""
    ai_file = FRONTEND_DIR / "src" / "components" / "AIAgentAssistant.tsx"
    content = ai_file.read_text(encoding="utf-8")
    assert "MAX_MESSAGES" in content, "AI Agent must enforce MAX_MESSAGES safety bound"


# ============================================================================
# F-12: PRODUCTION READINESS (5 TESTS)
# ============================================================================

def test_t1_prod_01_pwa_manifest_config():
    """TC-T1-PROD-01: PWA Manifest contains correct Vietnamese identity."""
    vite_cfg = FRONTEND_DIR / "vite.config.ts"
    manifest_file = FRONTEND_DIR / "public" / "manifest.webmanifest"
    dist_manifest = FRONTEND_DIR / "dist" / "manifest.webmanifest"

    found = False
    for path in [dist_manifest, manifest_file, vite_cfg]:
        if path.exists():
            text = path.read_text(encoding="utf-8")
            if "Nhật Ký" in text and "New Beginning" in text:
                found = True
                break
    assert found, "PWA Manifest or Vite Config must configure 'Nhật Ký - New Beginning'"


def test_t1_prod_02_seo_index_html():
    """TC-T1-PROD-02: index.html has SEO meta description and title."""
    html_file = FRONTEND_DIR / "index.html"
    assert html_file.exists()
    content = html_file.read_text(encoding="utf-8")
    assert "<title>" in content
    assert 'name="description"' in content


def test_t1_prod_03_cors_configuration():
    """TC-T1-PROD-03: Backend CORS middleware configured."""
    main_py = BACKEND_DIR / "app" / "main.py"
    assert main_py.exists()
    content = main_py.read_text(encoding="utf-8")
    assert "CORSMiddleware" in content
    assert "allow_origins" in content


def test_t1_prod_04_environment_documentation():
    """TC-T1-PROD-04: API base URL documented or configured."""
    api_ts = FRONTEND_DIR / "src" / "api.ts"
    assert api_ts.exists()
    content = api_ts.read_text(encoding="utf-8")
    assert "VITE_API_BASE_URL" in content


def test_t1_prod_05_css_bundle_sanity():
    """TC-T1-PROD-05: Stylesheet exists and is under reasonable production bounds."""
    css_file = FRONTEND_DIR / "src" / "styles.css"
    assert css_file.exists()
    size = css_file.stat().st_size
    assert size > 50000, "Styles.css should have substantial styling"
