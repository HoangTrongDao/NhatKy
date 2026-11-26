from fastapi.testclient import TestClient


def test_t4_scenario_01_onboarding_goal_reflection_journey(client: TestClient):
    """
    Scenario 1: Gen Z User Onboarding, Goal Setup & Reflection Journey
    1. Guest user registers as 'Minh Thư'.
    2. Logs in, receives JWT token, fetches current user profile.
    3. Sets a goal for the semester ('Học đệm guitar và viết bài hát đầu tay').
    4. Records an emotional reflection ('Áp lực kỳ thi', lessons, closure).
    5. Confirms dashboard reflects total_goals=1, total_reflections=1, days_since_joined>=0.
    """
    # Step 1: Registration
    reg = client.post("/api/v1/auth/register", json={
        "email": "minhthu@example.com",
        "password": "securepassword123",
        "display_name": "Minh Thư ✨",
    })
    assert reg.status_code == 201
    user_id = reg.json()["id"]

    # Step 2: Login & Fetch Me
    login = client.post("/api/v1/auth/login", data={
        "username": "minhthu@example.com",
        "password": "securepassword123",
    })
    assert login.status_code == 200
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    me = client.get("/api/v1/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["display_name"] == "Minh Thư ✨"

    # Step 3: Create Goal
    create_goal = client.post("/api/v1/goals", json={
        "title": "Học đệm guitar và viết bài hát đầu tay",
        "description": "Dành 30 phút mỗi tối để luyện ngón và viết giai điệu",
        "target_date": "2026-12-31",
        "status": "planned",
    }, headers=headers)
    assert create_goal.status_code == 201
    assert create_goal.json()["status"] == "planned"

    # Step 4: Record Emotional Reflection
    create_ref = client.post("/api/v1/reflections", json={
        "situation": "Áp lực trước kỳ thi cuối kỳ môn Giải tích",
        "feelings": "Căng thẳng, lo lắng không bắt kịp các bạn",
        "lesson": "Chia nhỏ đề cương và xin bạn bè hỗ trợ thay vì chịu đựng một mình",
        "closure_note": "Hít thở sâu, mình đã nỗ lực hết mình rồi!",
    }, headers=headers)
    assert create_ref.status_code == 201

    # Step 5: Dashboard verification
    stats = client.get("/api/v1/stats/dashboard", headers=headers).json()
    assert stats["total_goals"] == 1
    assert stats["total_reflections"] == 1
    assert stats["days_since_joined"] >= 0


def test_t4_scenario_02_social_discovery_friend_messaging(client: TestClient):
    """
    Scenario 2: Social Discovery, Friend Connection & Private Messaging Loop
    1. 'Bảo Nam' and 'Khánh Vy' both register and log in.
    2. Bảo Nam views suggestions, discovers Khánh Vy's public profile.
    3. Bảo Nam sends friend request to Khánh Vy.
    4. Khánh Vy views incoming request in tab 'Lời mời'.
    5. Khánh Vy accepts request; mutual friendship is established.
    6. Bảo Nam navigates to chat and sends message.
    7. Khánh Vy sees unread badge, opens thread, reads message, and replies.
    """
    # 1. Register users
    reg1 = client.post("/api/v1/auth/register", json={"email": "baonam@example.com", "password": "pass123456", "display_name": "Bảo Nam"}).json()
    reg2 = client.post("/api/v1/auth/register", json={"email": "khanhvy@example.com", "password": "pass123456", "display_name": "Khánh Vy"}).json()
    u1_id, u2_id = reg1["id"], reg2["id"]

    t1 = client.post("/api/v1/auth/login", data={"username": "baonam@example.com", "password": "pass123456"}).json()["access_token"]
    t2 = client.post("/api/v1/auth/login", data={"username": "khanhvy@example.com", "password": "pass123456"}).json()["access_token"]
    h1, h2 = {"Authorization": f"Bearer {t1}"}, {"Authorization": f"Bearer {t2}"}

    # 2. View suggestions & public profile
    suggestions = client.get("/api/v1/friends/suggestions", headers=h1).json()
    assert any(s["id"] == u2_id for s in suggestions)
    pub_prof = client.get(f"/api/v1/profile/{u2_id}").json()
    assert pub_prof["display_name"] == "Khánh Vy"

    # 3. Send friend request
    send_req = client.post(f"/api/v1/friends/requests/{u2_id}", headers=h1)
    assert send_req.status_code == 201

    # 4. View incoming request
    received = client.get("/api/v1/friends/requests", headers=h2).json()
    assert len(received) >= 1
    req_id = received[0]["id"]
    assert received[0]["sender"]["id"] == u1_id

    # 5. Accept request
    accept_resp = client.post(f"/api/v1/friends/requests/{req_id}/accept", headers=h2)
    assert accept_resp.status_code == 200

    # 6. Bảo Nam sends message
    send_msg = client.post(f"/api/v1/messages/{u2_id}", json={"content": "Chào Khánh Vy, làm quen nha!"}, headers=h1)
    assert send_msg.status_code == 201

    # 7. Khánh Vy checks unread, opens chat, replies
    unread = client.get("/api/v1/messages/unread-count", headers=h2).json()["unread_count"]
    assert unread == 1

    chat_history = client.get(f"/api/v1/messages/{u1_id}", headers=h2).json()
    assert len(chat_history) == 1
    assert chat_history[0]["content"] == "Chào Khánh Vy, làm quen nha!"

    # Unread now 0
    assert client.get("/api/v1/messages/unread-count", headers=h2).json()["unread_count"] == 0

    # Reply
    reply = client.post(f"/api/v1/messages/{u1_id}", json={"content": "Chào Bảo Nam, rất vui được kết nối!"}, headers=h2)
    assert reply.status_code == 201


def test_t4_scenario_03_locket_daily_sharing_and_reactions(client: TestClient):
    """
    Scenario 3: Locket Daily Photo Sharing & Multi-Reaction Loop
    1. User 1 captures photo, enters caption 'Hoàng hôn bên hồ Tây'.
    2. Publishes locket to 'friends'.
    3. User 1's post appears in /lockets/my.
    4. Friend (User 2) views post in /lockets/friends.
    5. Friend reacts with '❤️' and '🔥'.
    6. User 1 verifies reactions recorded.
    7. User 1 cleans up / deletes locket at end of day.
    """
    # Setup friends
    reg1 = client.post("/api/v1/auth/register", json={"email": "locket_u1@example.com", "password": "password123", "display_name": "Locket Poster"}).json()
    reg2 = client.post("/api/v1/auth/register", json={"email": "locket_u2@example.com", "password": "password123", "display_name": "Locket Reactor"}).json()
    u1_id, u2_id = reg1["id"], reg2["id"]

    t1 = client.post("/api/v1/auth/login", data={"username": "locket_u1@example.com", "password": "password123"}).json()["access_token"]
    t2 = client.post("/api/v1/auth/login", data={"username": "locket_u2@example.com", "password": "password123"}).json()["access_token"]
    h1, h2 = {"Authorization": f"Bearer {t1}"}, {"Authorization": f"Bearer {t2}"}

    client.post(f"/api/v1/friends/requests/{u2_id}", headers=h1)
    req_id = client.get("/api/v1/friends/requests", headers=h2).json()[0]["id"]
    client.post(f"/api/v1/friends/requests/{req_id}/accept", headers=h2)

    # Step 1 & 2: Post Locket
    post_resp = client.post("/api/v1/lockets", json={
        "image_url": "data:image/jpeg;base64,sunsetbase64photo",
        "caption": "Hoàng hôn bên hồ Tây",
        "visibility": "friends",
    }, headers=h1)
    assert post_resp.status_code == 201
    lid = post_resp.json()["id"]

    # Step 3: Check in /lockets/my
    my_feed = client.get("/api/v1/lockets/my", headers=h1).json()
    assert any(item["id"] == lid for item in my_feed)

    # Step 4: Friend views in /lockets/friends
    friends_feed = client.get("/api/v1/lockets/friends", headers=h2).json()
    assert any(item["id"] == lid for item in friends_feed)

    # Step 5: Friend reacts with ❤️ and 🔥
    client.post(f"/api/v1/lockets/{lid}/react", json={"emoji": "❤️"}, headers=h2)
    client.post(f"/api/v1/lockets/{lid}/react", json={"emoji": "🔥"}, headers=h2)

    # Step 6: User 1 verifies reactions
    feed_check = client.get("/api/v1/lockets/my", headers=h1).json()
    target_locket = next(item for item in feed_check if item["id"] == lid)
    assert "❤️" in target_locket["reactions"] and u2_id in target_locket["reactions"]["❤️"]
    assert "🔥" in target_locket["reactions"] and u2_id in target_locket["reactions"]["🔥"]

    # Step 7: Delete locket
    del_resp = client.delete(f"/api/v1/lockets/{lid}", headers=h1)
    assert del_resp.status_code == 204


def test_t4_scenario_04_private_to_public_memory_community(client: TestClient):
    """
    Scenario 4: Private to Public Memory Publishing & Community Engagement
    1. User writes private diary entry about volunteering in Đà Lạt.
    2. Confirms entry is private: exists in /memories, not in /community/feed.
    3. Edits memory: adds image_url and sets visibility='public'.
    4. Community feed now shows the memory with author display_name.
    5. Other users/guests read it safely without author email disclosure.
    """
    reg = client.post("/api/v1/auth/register", json={
        "email": "volunteer@example.com",
        "password": "volunteerpassword123",
        "display_name": "Tình Nguyện Viên 🍀",
    }).json()
    t = client.post("/api/v1/auth/login", data={"username": "volunteer@example.com", "password": "volunteerpassword123"}).json()["access_token"]
    headers = {"Authorization": f"Bearer {t}"}

    # Step 1: Write private diary
    create = client.post("/api/v1/memories", json={
        "title": "Chuyến tình nguyện ấm áp tại Đà Lạt",
        "content": "Một tuần trồng cây và dạy học cho các em nhỏ vùng cao.",
        "visibility": "private",
    }, headers=headers)
    assert create.status_code == 201
    mid = create.json()["id"]

    # Step 2: Confirm private isolation
    my_memories = client.get("/api/v1/memories", headers=headers).json()
    assert any(m["id"] == mid for m in my_memories)

    comm_feed1 = client.get("/api/v1/community/feed").json()
    assert not any(m["id"] == mid for m in comm_feed1)

    # Step 3: Edit and make public
    patch_resp = client.patch(f"/api/v1/memories/{mid}", json={
        "image_url": "https://example.com/dalat_kids.jpg",
        "visibility": "public",
    }, headers=headers)
    assert patch_resp.status_code == 200

    # Step 4 & 5: Confirm public in community with author name and no email
    comm_feed2 = client.get("/api/v1/community/feed").json()
    matching = [m for m in comm_feed2 if m["id"] == mid]
    assert len(matching) == 1
    assert matching[0]["title"] == "Chuyến tình nguyện ấm áp tại Đà Lạt"
    assert matching[0]["author"] == "Tình Nguyện Viên 🍀"
    assert "email" not in matching[0]


def test_t4_scenario_05_profile_customization_and_password_lifecycle(client: TestClient):
    """
    Scenario 5: Profile Customization, Security Password Change & Session Renewal
    1. User views profile, updates bio and avatar_url.
    2. Confirms profile update persists.
    3. Changes password from 'initialpass123' to 'newcomplexpass789'.
    4. Tries login with old password -> rejected 401.
    5. Logs in with new password -> 200, receives new JWT token.
    6. Confirms new token accesses user resources.
    """
    client.post("/api/v1/auth/register", json={
        "email": "lifecycle_user@example.com",
        "password": "initialpass123",
        "display_name": "Lifecycle Tester",
    })
    t1 = client.post("/api/v1/auth/login", data={"username": "lifecycle_user@example.com", "password": "initialpass123"}).json()["access_token"]
    h1 = {"Authorization": f"Bearer {t1}"}

    # Step 1 & 2: Update Profile
    update = client.patch("/api/v1/profile", json={
        "display_name": "Lifecycle Tester (Updated) 🚀",
        "bio": "Học tập không ngừng, chia sẻ điều hay.",
        "avatar_url": "https://example.com/avatar_pro.png",
    }, headers=h1)
    assert update.status_code == 200
    assert update.json()["display_name"] == "Lifecycle Tester (Updated) 🚀"

    # Step 3: Change Password
    change_pass = client.post("/api/v1/auth/change-password", json={
        "current_password": "initialpass123",
        "new_password": "newcomplexpass789",
    }, headers=h1)
    assert change_pass.status_code == 200

    # Step 4: Old password rejected
    old_login = client.post("/api/v1/auth/login", data={
        "username": "lifecycle_user@example.com",
        "password": "initialpass123",
    })
    assert old_login.status_code == 401

    # Step 5 & 6: New password login
    new_login = client.post("/api/v1/auth/login", data={
        "username": "lifecycle_user@example.com",
        "password": "newcomplexpass789",
    })
    assert new_login.status_code == 200
    new_token = new_login.json()["access_token"]
    h2 = {"Authorization": f"Bearer {new_token}"}

    me = client.get("/api/v1/auth/me", headers=h2)
    assert me.status_code == 200
    assert me.json()["display_name"] == "Lifecycle Tester (Updated) 🚀"
