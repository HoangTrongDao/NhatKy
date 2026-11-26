from fastapi.testclient import TestClient


def _make_friends(client: TestClient, user_a: dict, user_b: dict):
    client.post(f"/api/v1/friends/requests/{user_b['user_id']}", headers=user_a["headers"])
    req_id = client.get("/api/v1/friends/requests", headers=user_b["headers"]).json()[0]["id"]
    client.post(f"/api/v1/friends/requests/{req_id}/accept", headers=user_b["headers"])


def test_t3_pair_01_auth_and_memories(client: TestClient):
    """TC-T3-PAIR-01 (Auth + Memories): Register, login, create memory, verify in user's index."""
    reg = client.post("/api/v1/auth/register", json={
        "email": "pair01@example.com", "password": "password123", "display_name": "Pair01 User"
    })
    assert reg.status_code == 201
    login = client.post("/api/v1/auth/login", data={"username": "pair01@example.com", "password": "password123"})
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    create = client.post("/api/v1/memories", json={"title": "P1 Memory", "content": "P1 Content"}, headers=headers)
    assert create.status_code == 201

    listing = client.get("/api/v1/memories", headers=headers)
    assert listing.status_code == 200
    assert any(m["title"] == "P1 Memory" for m in listing.json())


def test_t3_pair_02_memories_and_community(client: TestClient, auth_headers: dict):
    """TC-T3-PAIR-02 (Memories + Community): Public memory immediately surfaces in community feed."""
    create = client.post("/api/v1/memories", json={
        "title": "Community Bound Memory",
        "content": "Shared with everyone",
        "visibility": "public"
    }, headers=auth_headers)
    assert create.status_code == 201
    mid = create.json()["id"]

    feed = client.get("/api/v1/community/feed").json()
    found = [m for m in feed if m["id"] == mid]
    assert len(found) == 1
    assert found[0]["title"] == "Community Bound Memory"
    assert found[0]["author"] == "User One"


def test_t3_pair_03_memories_visibility_toggle_community(client: TestClient, auth_headers: dict):
    """TC-T3-PAIR-03 (Memories Visibility Toggle + Community): Public memory vanishes when patched to private."""
    create = client.post("/api/v1/memories", json={
        "title": "Toggle Memory",
        "content": "Starts public",
        "visibility": "public"
    }, headers=auth_headers)
    mid = create.json()["id"]

    # Verify initially present
    assert any(m["id"] == mid for m in client.get("/api/v1/community/feed").json())

    # Switch to private
    client.patch(f"/api/v1/memories/{mid}", json={"visibility": "private"}, headers=auth_headers)

    # Verify no longer in community
    assert not any(m["id"] == mid for m in client.get("/api/v1/community/feed").json())


def test_t3_pair_04_auth_goals_dashboard(client: TestClient, user1: dict):
    """TC-T3-PAIR-04 (Auth + Goals + Dashboard): Multiple goals reflected in dashboard stats."""
    headers = user1["headers"]
    g1 = client.post("/api/v1/goals", json={"title": "Goal 1", "status": "planned"}, headers=headers).json()["id"]
    g2 = client.post("/api/v1/goals", json={"title": "Goal 2", "status": "in_progress"}, headers=headers).json()["id"]
    g3 = client.post("/api/v1/goals", json={"title": "Goal 3", "status": "completed"}, headers=headers).json()["id"]

    stats = client.get("/api/v1/stats/dashboard", headers=headers).json()
    assert stats["total_goals"] >= 3
    assert stats["goals_completed"] >= 1
    assert stats["goals_in_progress"] >= 1


def test_t3_pair_05_auth_reflections_dashboard(client: TestClient, user1: dict):
    """TC-T3-PAIR-05 (Auth + Reflections + Dashboard): Reflections count updates dashboard."""
    headers = user1["headers"]
    client.post("/api/v1/reflections", json={"situation": "Ref 1"}, headers=headers)
    client.post("/api/v1/reflections", json={"situation": "Ref 2"}, headers=headers)

    stats = client.get("/api/v1/stats/dashboard", headers=headers).json()
    assert stats["total_reflections"] >= 2


def test_t3_pair_06_friends_messages_access_control(client: TestClient, user1: dict, user2: dict):
    """TC-T3-PAIR-06 (Friends + Messages Access Control): Cannot message before friendship; can message after."""
    # Attempt to message without friendship -> 403
    blocked = client.post(f"/api/v1/messages/{user2['user_id']}", json={"content": "Hi stranger"}, headers=user1["headers"])
    assert blocked.status_code == 403

    # Establish friendship
    _make_friends(client, user1, user2)

    # Messaging now succeeds -> 201
    allowed = client.post(f"/api/v1/messages/{user2['user_id']}", json={"content": "Hi friend!"}, headers=user1["headers"])
    assert allowed.status_code == 201


def test_t3_pair_07_messages_realtime_unread_count(client: TestClient, user1: dict, user2: dict):
    """TC-T3-PAIR-07 (Messages + Realtime Unread Count): Send 3 messages, check unread=3, open thread, unread=0."""
    _make_friends(client, user1, user2)

    client.post(f"/api/v1/messages/{user2['user_id']}", json={"content": "Msg 1"}, headers=user1["headers"])
    client.post(f"/api/v1/messages/{user2['user_id']}", json={"content": "Msg 2"}, headers=user1["headers"])
    client.post(f"/api/v1/messages/{user2['user_id']}", json={"content": "Msg 3"}, headers=user1["headers"])

    # Receiver checks unread count
    unread1 = client.get("/api/v1/messages/unread-count", headers=user2["headers"]).json()
    assert unread1["unread_count"] == 3

    # Receiver opens thread
    client.get(f"/api/v1/messages/{user1['user_id']}", headers=user2["headers"])

    # Unread count resets
    unread2 = client.get("/api/v1/messages/unread-count", headers=user2["headers"]).json()
    assert unread2["unread_count"] == 0


def test_t3_pair_08_locket_friends_interaction(client: TestClient, user1: dict, user2: dict, user3: dict):
    """TC-T3-PAIR-08 (Locket + Friends Interaction): Friends see friends locket, strangers do not."""
    # user1 and user2 are friends
    _make_friends(client, user1, user2)

    # user1 posts friends locket
    client.post("/api/v1/lockets", json={
        "image_url": "data:image/jpeg;base64,mocklocketfriends",
        "caption": "For friends only",
        "visibility": "friends",
    }, headers=user1["headers"])

    # user2 (friend) sees it
    u2_feed = client.get("/api/v1/lockets/friends", headers=user2["headers"]).json()
    assert any(l["caption"] == "For friends only" for l in u2_feed)

    # user3 (stranger) does not see it
    u3_feed = client.get("/api/v1/lockets/friends", headers=user3["headers"]).json()
    assert not any(l["caption"] == "For friends only" for l in u3_feed)


def test_t3_pair_09_locket_multi_emoji_reaction_loop(client: TestClient, user1: dict, user2: dict):
    """TC-T3-PAIR-09 (Locket + Multi-Emoji Reaction Loop): Friend reacts with multiple emojis."""
    create = client.post("/api/v1/lockets", json={
        "image_url": "data:image/jpeg;base64,reactphoto",
        "caption": "React to my photo",
        "visibility": "public",
    }, headers=user1["headers"])
    lid = create.json()["id"]

    # user2 reacts ❤️ and 🔥
    client.post(f"/api/v1/lockets/{lid}/react", json={"emoji": "❤️"}, headers=user2["headers"])
    resp = client.post(f"/api/v1/lockets/{lid}/react", json={"emoji": "🔥"}, headers=user2["headers"])

    reactions = resp.json()["reactions"]
    assert "❤️" in reactions and user2["user_id"] in reactions["❤️"]
    assert "🔥" in reactions and user2["user_id"] in reactions["🔥"]


def test_t3_pair_10_profile_update_public_and_community_sync(client: TestClient, user1: dict):
    """TC-T3-PAIR-10 (Profile Update + Public & Community Sync): Updating name updates community author name."""
    # User creates public memory
    client.post("/api/v1/memories", json={"title": "Sync Test", "content": "Checking sync", "visibility": "public"}, headers=user1["headers"])

    # Update profile
    client.patch("/api/v1/profile", json={"display_name": "Ngọc Hân ✨"}, headers=user1["headers"])

    # Public profile endpoint reflects new name
    pub = client.get(f"/api/v1/profile/{user1['user_id']}").json()
    assert pub["display_name"] == "Ngọc Hân ✨"

    # Community feed reflects new name
    feed = client.get("/api/v1/community/feed").json()
    matching = [m for m in feed if m["title"] == "Sync Test"]
    assert len(matching) > 0
    assert matching[0]["author"] == "Ngọc Hân ✨"


def test_t3_pair_11_auth_password_change_session_validation(client: TestClient, user1: dict):
    """TC-T3-PAIR-11 (Auth Password Change + Session Validation): Old password rejected, new accepted."""
    client.post("/api/v1/auth/change-password", json={
        "current_password": "password123",
        "new_password": "newsecurepassword999",
    }, headers=user1["headers"])

    # Old login fails
    old_login = client.post("/api/v1/auth/login", data={"username": user1["email"], "password": "password123"})
    assert old_login.status_code == 401

    # New login succeeds
    new_login = client.post("/api/v1/auth/login", data={"username": user1["email"], "password": "newsecurepassword999"})
    assert new_login.status_code == 200


def test_t3_pair_12_friends_unfriend_messaging_revocation(client: TestClient, user1: dict, user2: dict):
    """TC-T3-PAIR-12 (Friends Unfriend + Messaging Revocation): Unfriending blocks subsequent messaging."""
    _make_friends(client, user1, user2)

    # Messaging allowed
    assert client.post(f"/api/v1/messages/{user2['user_id']}", json={"content": "Msg 1"}, headers=user1["headers"]).status_code == 201

    # Unfriend
    client.delete(f"/api/v1/friends/{user2['user_id']}", headers=user1["headers"])

    # Messaging now blocked
    assert client.post(f"/api/v1/messages/{user2['user_id']}", json={"content": "Msg 2"}, headers=user1["headers"]).status_code == 403


def test_t3_pair_13_friend_suggestions_request_lifecycle(client: TestClient, user1: dict, user2: dict):
    """TC-T3-PAIR-13 (Friend Suggestions + Request Lifecycle): User with pending request removed from suggestions."""
    # Before request, user2 is in user1 suggestions
    sug_before = client.get("/api/v1/friends/suggestions", headers=user1["headers"]).json()
    assert any(s["id"] == user2["user_id"] for s in sug_before)

    # Send request
    client.post(f"/api/v1/friends/requests/{user2['user_id']}", headers=user1["headers"])

    # After request, user2 is no longer suggested
    sug_after = client.get("/api/v1/friends/suggestions", headers=user1["headers"]).json()
    assert not any(s["id"] == user2["user_id"] for s in sug_after)


def test_t3_pair_14_dashboard_recent_memory_sync(client: TestClient, user1: dict):
    """TC-T3-PAIR-14 (Dashboard Recent Memory Sync): Recent memory title tracks latest created memory."""
    headers = user1["headers"]
    client.post("/api/v1/memories", json={"title": "First Story", "content": "One"}, headers=headers)
    d1 = client.get("/api/v1/stats/dashboard", headers=headers).json()
    assert d1["recent_memory_title"] == "First Story"

    client.post("/api/v1/memories", json={"title": "Second Story", "content": "Two"}, headers=headers)
    d2 = client.get("/api/v1/stats/dashboard", headers=headers).json()
    assert d2["recent_memory_title"] == "Second Story"


def test_t3_pair_15_pwa_route_protection_public_access(client: TestClient):
    """TC-T3-PAIR-15 (PWA + Route Protection & Public Access): Public feed works without auth; private APIs return 401."""
    # Public endpoints work for guests
    assert client.get("/api/v1/community/feed").status_code == 200
    assert client.get("/api/v1/health").status_code == 200

    # Private endpoints require auth
    assert client.get("/api/v1/auth/me").status_code == 401
    assert client.get("/api/v1/memories").status_code == 401
    assert client.get("/api/v1/goals").status_code == 401
    assert client.get("/api/v1/friends").status_code == 401
    assert client.get("/api/v1/messages/unread-count").status_code == 401
