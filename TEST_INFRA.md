# Kiến Trúc & Đặc Tả Kiểm Thử Toàn Diện (TEST_INFRA.md)
**Dự án:** Nhật Ký Của Tôi – New Beginning (PWA)  
**Tài liệu:** Dual Track E2E Test Infrastructure & Specification  
**Ngày phát hành:** 2026-11-26  
**Phiên bản:** 1.0.0 (Production Release Candidate)  

---

## 1. Triết Lý Kiểm Thử (Test Philosophy)

Hệ thống kiểm thử của dự án **Nhật Ký Của Tôi – New Beginning** được thiết kế và vận hành theo các nguyên tắc cốt lõi:

1. **Opaque-box Testing (Hộp đen mờ):**  
   Mọi ca kiểm thử tương tác với hệ thống qua các giao diện công khai: HTTP RESTful API endpoints, routing frontend, DOM/manifest/meta attributes, và custom window event contracts. Kiểm thử không dựa vào chi tiết cài đặt nội bộ (internal implementation details) mà đánh giá hệ thống hoàn toàn dưới góc nhìn của người dùng cuối (End-User) và đặc tả yêu cầu người dùng (User Requirements).

2. **Requirement-Driven & Traceability (Định hướng yêu cầu):**  
   Mọi kịch bản kiểm thử đều có nguồn gốc thẩm quyền rõ ràng từ `ORIGINAL_REQUEST.md` (R1: UI/UX & Responsive, R2: Tính năng cốt lõi, R3: Tối ưu Production) và `PROJECT.md` (26 hạng mục tính năng & 4 milestone). Không viết kiểm thử giả tạo (facade tests), không viết test phụ thuộc thứ tự thực thi.

3. **Deterministic & Isolated State (Cô lập & Tái lập chính xác):**  
   Mỗi suite kiểm thử thiết lập môi trường dữ liệu độc lập (in-memory isolated state hoặc scoped database session), tự chuẩn bị fixtures, thực thi và dọn dẹp sạch sẽ sau mỗi lần chạy.

4. **Adversarial & Boundary Verification (Kiểm thử nghịch đảo & Biên giới hạn):**  
   Chủ động kiểm tra các điều kiện khắc nghiệt: payload cực lớn (10.000 ký tự), ký tự Unicode tiếng Việt đặc biệt, injection payloads, email trùng lặp, quyền sở hữu chéo tài khoản (cross-user authorization leakage), chu kỳ trạng thái và giới hạn phân trang.

---

## 2. Bảng Ánh Xạ Danh Mục Tính Năng (Feature Inventory Mapping)

Hệ thống kiểm thử bao phủ toàn bộ 12 phân hệ tính năng và yêu cầu sản xuất:

| ID Phân Hệ | Tên Tính Năng | Tuyến Đường Frontend | Endpoints Backend | Hạng Mục PROJECT.md | Trọng Tâm Nghiệm Thu |
|:---|:---|:---|:---|:---|:---|
| **F-01** | **Auth & Xác thực** | `/login`, `/register`, `/forgot-password` | `POST /auth/register`<br>`POST /auth/login`<br>`GET /auth/me`<br>`POST /auth/change-password`<br>`POST /auth/forgot-password` | Items 10, 26 | Đăng ký, đăng nhập JWT, validation 8-128 chars, đổi mật khẩu, quên mật khẩu, chuyển hướng sau login về `/`. |
| **F-02** | **Memories (Ký ức)** | `/memories` | `GET /memories`<br>`POST /memories`<br>`GET /memories/{id}`<br>`PATCH /memories/{id}`<br>`DELETE /memories/{id}` | Items 11, 26 | CRUD hoàn chỉnh, hỗ trợ `image_url`, tìm kiếm search, lọc visibility `private`/`public`, phân trang `limit`/`offset`, kiểm tra quyền sở hữu. |
| **F-03** | **Reflections (Nhìn lại)** | `/reflections` | `GET /reflections`<br>`POST /reflections`<br>`GET /reflections/{id}`<br>`PATCH /reflections/{id}`<br>`DELETE /reflections/{id}` | Items 12, 26 | 4 trường cảm xúc (`situation`, `feelings`, `lesson`, `closure_note`), đính kèm ảnh, đóng Lightbox bằng phím Escape, bảo vệ quyền riêng tư. |
| **F-04** | **Goals (Mục tiêu)** | `/goals` | `GET /goals`<br>`POST /goals`<br>`GET /goals/{id}`<br>`PATCH /goals/{id}`<br>`DELETE /goals/{id}` | Items 13, 26 | Workflow 3 trạng thái (`planned` ↔ `in_progress` ↔ `completed`), lọc status, chọn ngày `target_date`, ảnh mục tiêu, xóa có xác nhận. |
| **F-05** | **Locket (Khoảnh khắc)** | `/locket` | `POST /lockets`<br>`GET /lockets`<br>`GET /lockets/my`<br>`GET /lockets/friends`<br>`POST /lockets/{id}/react`<br>`DELETE /lockets/{id}` | Items 14, 26 | Chụp webcam/upload base64, trường chú thích `caption`, chế độ hiển thị 3 tabs (`my`, `friends`, `public`), thả cảm xúc emoji toggle, xóa locket. |
| **F-06** | **Friends (Bạn bè)** | `/friends` | `GET /friends`<br>`GET /friends/requests`<br>`GET /friends/sent`<br>`GET /friends/suggestions`<br>`POST /friends/requests/{userId}`<br>`POST /friends/requests/{id}/accept`<br>`DELETE /friends/requests/{id}`<br>`DELETE /friends/{userId}` | Items 15, 26 | 4 tabs (Bạn bè, Lời mời, Gợi ý, Đã gửi), gửi lời mời, chấp nhận tạo quan hệ 2 chiều, từ chối/hủy, hủy kết bạn (`removeFriend`), link profile `/profile/:id`, bảo vệ route `RequireUser`. |
| **F-07** | **Messages (Tin nhắn)** | `/messages` | `GET /messages/conversations`<br>`GET /messages/{userId}`<br>`POST /messages/{userId}`<br>`GET /messages/unread-count`<br>`PATCH /messages/{id}/read` | Items 16, 26 | Hội thoại bạn bè, gửi tin nhắn, đánh dấu đã đọc tự động khi mở, đếm tin chưa đọc, sự kiện realtime `nb_messages_updated`, điều hướng query `?user=`. |
| **F-08** | **Community (Cộng đồng)** | `/community` | `GET /community/feed` | Items 17, 26 | Bảng tin ký ức công khai (`visibility == 'public'`), ẩn email/thông tin nhạy cảm, hiển thị `author`, phân trang, modal Lightbox xem ảnh. |
| **F-09** | **Profile (Hồ sơ cá nhân)** | `/profile`, `/profile/:userId` | `GET /profile`<br>`GET /profile/{userId}`<br>`PATCH /profile` | Items 18, 26 | Xem hồ sơ riêng và hồ sơ công khai, cập nhật `display_name`, `bio`, `avatar_url`, đổi mật khẩu, đồng bộ tức thì lên user-pill Topbar. |
| **F-10** | **Dashboard (Bảng điều khiển)** | `/` (sau đăng nhập) | `GET /stats/dashboard` | Items 19, 26 | Thống kê `total_memories`, `total_reflections`, `total_goals`, `goals_completed`, `goals_in_progress`, `recent_memory_title`, `days_since_joined`, lối tắt nhanh. |
| **F-11** | **AI Agent (Trợ lý đồng hành)** | Popup & Floating FAB | Client-side intent matching & Event dispatch | Items 9, 26 | Kích hoạt qua CustomEvent `open-ai-agent`, hội thoại thấu cảm cho Gen Z (16-22 tuổi), giới hạn `MAX_MESSAGES = 30`, dọn dẹp timer chống rò rỉ bộ nhớ. |
| **F-12** | **Production Readiness** | PWA, SEO & Config | `GET /api/v1/health`<br>`manifest.webmanifest`<br>`index.html` | Items 1-8, 20-25 | Loại bỏ BrandQRCode, bổ sung PWABenefitsShowcase, responsive 375px không tràn ngang, PWA manifest tiếng Việt, thẻ SEO meta đầy đủ, CORS linh hoạt. |

---

## 3. Kiến Trúc Kiểm Thử 4 Tầng (4-Tier Test Architecture)

Hệ thống kiểm thử áp dụng mô hình phân tầng kim tự tháp (Test Pyramid) chặt chẽ:

```
                  ┌───────────────────────────────┐
                  │    Tier 4: End-to-End         │
                  │   Real-World Workflows        │  (>= 5 scenarios)
                  ├───────────────────────────────┤
                  │     Tier 3: Pairwise          │
                  │  Cross-Feature Combinations   │  (>= 15 combinations)
                  ├───────────────────────────────┤
                  │    Tier 2: Boundary/Corner    │
                  │   Adversarial & Edge Cases    │  (>= 5 per feature = 60+)
                  ├───────────────────────────────┤
                  │   Tier 1: Feature Coverage    │
                  │  Happy Paths & Specifications │  (>= 5 per feature = 60+)
                  └───────────────────────────────┘
```

---

### TIER 1: Feature Coverage (Bao Phủ Tính Năng Cơ Bản — Happy Paths)
*Quy chuẩn: Tối thiểu 5 ca kiểm thử độc lập cho mỗi phân hệ tính năng (12 phân hệ × 5 = 60+ ca kiểm thử).*

#### 1. F-01 Auth
- **TC-T1-AUTH-01:** Đăng ký tài khoản mới hợp lệ (`email`, `password`, `display_name`) trả về HTTP 201 và thông tin người dùng an toàn (không lộ mật khẩu).
- **TC-T1-AUTH-02:** Đăng nhập thành công với tài khoản đã đăng ký trả về HTTP 200 kèm JWT `access_token` và `token_type` "bearer".
- **TC-T1-AUTH-03:** Truy vấn thông tin tài khoản hiện tại qua `GET /auth/me` với Bearer Token hợp lệ trả về thông tin cá nhân chính xác.
- **TC-T1-AUTH-04:** Đổi mật khẩu thành công qua `POST /auth/change-password` với mật khẩu hiện tại chính xác và mật khẩu mới hợp lệ.
- **TC-T1-AUTH-05:** Khôi phục mật khẩu qua `POST /auth/forgot-password` cho phép đặt lại mật khẩu và đăng nhập thành công bằng mật khẩu mới.

#### 2. F-02 Memories
- **TC-T1-MEM-01:** Tạo ký ức mới với đầy đủ tiêu đề, nội dung, ảnh đính kèm và chế độ `private` trả về HTTP 201.
- **TC-T1-MEM-02:** Lấy danh sách ký ức của người dùng qua `GET /memories` trả về danh sách các ký ức đã tạo.
- **TC-T1-MEM-03:** Xem chi tiết một ký ức cụ thể qua `GET /memories/{id}` trả về đúng dữ liệu tiêu đề và nội dung.
- **TC-T1-MEM-04:** Cập nhật từng phần (PATCH) tiêu đề và nội dung ký ức qua `PATCH /memories/{id}` thành công với dữ liệu mới.
- **TC-T1-MEM-05:** Xóa ký ức qua `DELETE /memories/{id}` trả về HTTP 204 No Content, và không còn xuất hiện khi truy vấn lại.

#### 3. F-03 Reflections
- **TC-T1-REF-01:** Tạo bài suy ngẫm với đầy đủ 4 trường (`situation`, `feelings`, `lesson`, `closure_note`) và ảnh đính kèm trả về HTTP 201.
- **TC-T1-REF-02:** Lấy danh sách bài suy ngẫm qua `GET /reflections` bảo toàn nguyên vẹn 4 trường dữ liệu cảm xúc.
- **TC-T1-REF-03:** Truy vấn chi tiết một bài suy ngẫm theo ID qua `GET /reflections/{id}` thành công.
- **TC-T1-REF-04:** Cập nhật nội dung bài suy ngẫm qua `PATCH /reflections/{id}` ghi nhận các thay đổi thành công.
- **TC-T1-REF-05:** Xóa bài suy ngẫm qua `DELETE /reflections/{id}` trả về HTTP 204 No Content.

#### 4. F-04 Goals
- **TC-T1-GOAL-01:** Tạo mục tiêu cá nhân mới với tiêu đề, mô tả, ngày hoàn thành `target_date`, mặc định trạng thái `planned` trả về HTTP 201.
- **TC-T1-GOAL-02:** Lấy danh sách mục tiêu cá nhân qua `GET /goals` trả về HTTP 200.
- **TC-T1-GOAL-03:** Chuyển trạng thái mục tiêu từ `planned` sang `in_progress` qua `PATCH /goals/{id}` thành công.
- **TC-T1-GOAL-04:** Chuyển trạng thái mục tiêu sang `completed` qua `PATCH /goals/{id}` thành công.
- **TC-T1-GOAL-05:** Xóa mục tiêu qua `DELETE /goals/{id}` trả về HTTP 204 No Content.

#### 5. F-05 Locket
- **TC-T1-LOCK-01:** Đăng khoảnh khắc Locket với ảnh base64, chú thích `caption` và chế độ `friends` trả về HTTP 201.
- **TC-T1-LOCK-02:** Lấy bảng tin Locket chung qua `GET /lockets` hiển thị ảnh, chú thích và tên người đăng.
- **TC-T1-LOCK-03:** Lấy danh sách Locket riêng của tôi qua `GET /lockets/my` trả về đúng các bài của người dùng hiện tại.
- **TC-T1-LOCK-04:** Thả cảm xúc emoji vào bài Locket qua `POST /lockets/{id}/react` bật/tắt phản hồi thành công.
- **TC-T1-LOCK-05:** Chủ bài viết xóa Locket của mình qua `DELETE /lockets/{id}` trả về HTTP 204 No Content.

#### 6. F-06 Friends
- **TC-T1-FRND-01:** Gửi lời mời kết bạn tới người dùng khác qua `POST /friends/requests/{userId}` trả về HTTP 201.
- **TC-T1-FRND-02:** Người nhận kiểm tra danh sách lời mời nhận được qua `GET /friends/requests` thấy lời mời đang chờ (`pending`).
- **TC-T1-FRND-03:** Người gửi kiểm tra danh sách lời mời đã gửi qua `GET /friends/sent` thấy lời mời của mình.
- **TC-T1-FRND-04:** Người nhận chấp nhận lời mời kết bạn qua `POST /friends/requests/{id}/accept` thiết lập quan hệ bạn bè hai chiều.
- **TC-T1-FRND-05:** Hủy kết bạn qua `DELETE /friends/{userId}` xóa sạch quan hệ bạn bè giữa hai người dùng.

#### 7. F-07 Messages
- **TC-T1-MSG-01:** Người dùng gửi tin nhắn trò chuyện cho bạn bè qua `POST /messages/{userId}` trả về HTTP 201.
- **TC-T1-MSG-02:** Người nhận kiểm tra số tin nhắn chưa đọc qua `GET /messages/unread-count` nhận về giá trị dương.
- **TC-T1-MSG-03:** Người nhận lấy danh sách hội thoại qua `GET /messages/conversations` thấy bản xem trước tin nhắn mới nhất.
- **TC-T1-MSG-04:** Người nhận mở lịch sử tin nhắn qua `GET /messages/{userId}`, hệ thống tự động đánh dấu đã đọc (`read_at` được gán).
- **TC-T1-MSG-05:** Đánh dấu đã đọc thủ công qua `PATCH /messages/{id}/read` trả về HTTP 200.

#### 8. F-08 Community
- **TC-T1-COMM-01:** Truy vấn bảng tin cộng đồng qua `GET /community/feed` trả về HTTP 200 với các bài viết công khai.
- **TC-T1-COMM-02:** Bảng tin cộng đồng chỉ hiển thị tên hiển thị `author` của tác giả, tuyệt đối không lộ email hay mật khẩu.
- **TC-T1-COMM-03:** Hỗ trợ phân trang bảng tin cộng đồng với hai tham số `limit` và `offset`.
- **TC-T1-COMM-04:** Ký ức có chế độ riêng tư (`private`) không bao giờ xuất hiện trên bảng tin cộng đồng.
- **TC-T1-COMM-05:** Bài viết cộng đồng chứa đầy đủ trường mốc thời gian diễn ra `occurred_at` và ngày đăng `created_at`.

#### 9. F-09 Profile
- **TC-T1-PROF-01:** Xem thông tin hồ sơ của chính mình qua `GET /profile` trả về đầy đủ email, tên hiển thị, tiểu sử, ảnh đại diện.
- **TC-T1-PROF-02:** Cập nhật thông tin cá nhân (tên hiển thị, tiểu sử) qua `PATCH /profile` thành công.
- **TC-T1-PROF-03:** Cập nhật đường dẫn ảnh đại diện `avatar_url` trong hồ sơ cá nhân thành công.
- **TC-T1-PROF-04:** Xem hồ sơ công khai của bạn bè qua `GET /profile/{userId}` chỉ trả về dữ liệu an toàn, không có email.
- **TC-T1-PROF-05:** Truy vấn hồ sơ công khai của ID người dùng không tồn tại trả về HTTP 404 Not Found.

#### 10. F-10 Dashboard
- **TC-T1-DASH-01:** Truy vấn số liệu tổng quan hành trình qua `GET /stats/dashboard` trả về `total_memories`, `total_reflections`, `total_goals`.
- **TC-T1-DASH-02:** Thống kê phản ánh chính xác số lượng mục tiêu đã hoàn thành `goals_completed` và đang thực hiện `goals_in_progress`.
- **TC-T1-DASH-03:** Thống kê trả về đúng tiêu đề kỷ niệm gần nhất `recent_memory_title`.
- **TC-T1-DASH-04:** Thống kê số ngày đồng hành `days_since_joined` là số nguyên không âm (>= 0).
- **TC-T1-DASH-05:** Truy cập thống kê khi chưa đăng nhập trả về HTTP 401 Unauthorized.

#### 11. F-11 AI Agent
- **TC-T1-AI-01:** Kiểm tra hợp đồng sự kiện cửa sổ `open-ai-agent` kích hoạt mở popover trợ lý AI.
- **TC-T1-AI-02:** Kiểm tra khớp ý định (intent matching) cho câu hỏi gợi ý viết nhật ký ("gợi ý viết nhật ký").
- **TC-T1-AI-03:** Kiểm tra khớp ý định cho câu hỏi về tính năng Locket ảnh bạn bè ("locket").
- **TC-T1-AI-04:** Kiểm tra khớp ý định cho câu hỏi về thiết lập mục tiêu cho lứa tuổi 16-22 ("mục tiêu").
- **TC-T1-AI-05:** Kiểm tra giới hạn bộ nhớ hội thoại `MAX_MESSAGES = 30` và nút làm mới trò chuyện.

#### 12. F-12 Production Readiness
- **TC-T1-PROD-01:** Kiểm tra cấu hình PWA Manifest có tên chính thức "Nhật Ký Của Tôi – New Beginning", ngôn ngữ tiếng Việt (`lang: 'vi'`), `theme_color` #f5efe6.
- **TC-T1-PROD-02:** Kiểm tra `index.html` có đủ thẻ `<title>`, `<meta name="description">` chuẩn SEO (>= 50 ký tự), các thẻ Open Graph (`og:title`, `og:description`, `og:image`), canonical và robots.
- **TC-T1-PROD-03:** Kiểm tra cấu hình CORS trong `backend/app/main.py` tích hợp `settings.allowed_origins` và regex tên miền custom .com.
- **TC-T1-PROD-04:** Kiểm tra tài liệu biến môi trường `frontend/.env.example` và `frontend/.env` ghi nhận rõ `VITE_API_BASE_URL` và `VITE_APP_URL`.
- **TC-T1-PROD-05:** Kiểm tra kích thước gói CSS bundle tuân thủ ngưỡng gia tăng tối đa 10% (baseline 140.041 bytes, ngưỡng <= 154.045 bytes).

---

### TIER 2: Boundary & Corner Cases (Kiểm Thử Biên, Nghịch Đảo & Ngoại Lệ)
*Quy chuẩn: Tối thiểu 5 ca kiểm thử biên/nghịch đảo cho mỗi phân hệ (12 phân hệ × 5 = 60+ ca kiểm thử).*

#### 1. F-01 Auth Boundaries
- **TC-T2-AUTH-01:** Đăng ký trùng lặp email đã có trong hệ thống bị từ chối với HTTP 409 Conflict.
- **TC-T2-AUTH-02:** Đăng ký với mật khẩu ngắn hơn 8 ký tự bị từ chối với HTTP 422 Unprocessable Entity.
- **TC-T2-AUTH-03:** Đăng ký với mật khẩu độ dài tối đa cho phép (128 ký tự) được chấp nhận thành công.
- **TC-T2-AUTH-04:** Đăng ký với định dạng email sai (ví dụ: "invalid-email") bị từ chối với HTTP 422.
- **TC-T2-AUTH-05:** Đăng nhập với mật khẩu sai trả về HTTP 401 Unauthorized kèm thông báo lỗi thích hợp.

#### 2. F-02 Memories Boundaries
- **TC-T2-MEM-01:** Tiêu đề ký ức vượt quá 160 ký tự bị từ chối với HTTP 422.
- **TC-T2-MEM-02:** Tiêu đề ký ức rỗng (0 ký tự) bị từ chối với HTTP 422.
- **TC-T2-MEM-03:** Kiểm tra cách ly bảo mật: Người dùng B truy vấn, sửa hoặc xóa ký ức của Người dùng A bị từ chối với HTTP 404 Not Found.
- **TC-T2-MEM-04:** Thao tác trên ID ký ức không tồn tại (ví dụ: 999999) trả về HTTP 404.
- **TC-T2-MEM-05:** Phân trang với `offset` vượt quá tổng số bản ghi trả về mảng rỗng `[]` an toàn.

#### 3. F-03 Reflections Boundaries
- **TC-T2-REF-01:** Tình huống suy ngẫm (`situation`) vượt quá 160 ký tự bị từ chối với HTTP 422.
- **TC-T2-REF-02:** Tình huống rỗng (0 ký tự) bị từ chối với HTTP 422.
- **TC-T2-REF-03:** Kiểm thử tải văn bản cực lớn (10.000 ký tự cho cảm xúc và bài học) được lưu trữ đầy đủ không bị cắt xén.
- **TC-T2-REF-04:** Người dùng B tìm cách sửa hoặc xóa suy ngẫm của Người dùng A bị trả về HTTP 404.
- **TC-T2-REF-05:** Thao tác CRUD suy ngẫm khi chưa có token xác thực bị chặn với HTTP 401 Unauthorized.

#### 4. F-04 Goals Boundaries
- **TC-T2-GOAL-01:** Tiêu đề mục tiêu vượt quá 160 ký tự bị từ chối với HTTP 422.
- **TC-T2-GOAL-02:** Cập nhật trạng thái mục tiêu với giá trị không hợp lệ (ví dụ: "unknown") bị từ chối với HTTP 422.
- **TC-T2-GOAL-03:** Chu kỳ chuyển trạng thái: cho phép chuyển từ `completed` quay ngược về `planned` hoặc `in_progress` linh hoạt.
- **TC-T2-GOAL-04:** Người dùng B tìm cách thao tác trên mục tiêu của Người dùng A bị từ chối với HTTP 404.
- **TC-T2-GOAL-05:** Ngày hoàn thành `target_date` ở quá khứ xa hoặc tương lai xa được xử lý chính xác.

#### 5. F-05 Locket Boundaries
- **TC-T2-LOCK-01:** Chú thích Locket vượt quá 255 ký tự bị từ chối với HTTP 422.
- **TC-T2-LOCK-02:** Chế độ hiển thị Locket không hợp lệ (ngoài `friends`/`public`/`private`) bị từ chối với HTTP 422.
- **TC-T2-LOCK-03:** Tải lên chuỗi ảnh base64 kích thước lớn (trên 500KB) được tiếp nhận và phản hồi nguyên vẹn.
- **TC-T2-LOCK-04:** Thả nhiều emoji khác nhau trên cùng một bài Locket được lưu trữ độc lập theo từng loại emoji.
- **TC-T2-LOCK-05:** Người không phải chủ bài viết cố tình xóa Locket bị từ chối với HTTP 404.

#### 6. F-06 Friends Boundaries
- **TC-T2-FRND-01:** Tự gửi lời mời kết bạn cho chính mình bị từ chối với HTTP 400 Bad Request.
- **TC-T2-FRND-02:** Gửi lời mời kết bạn trùng lặp khi đã có lời mời chờ bị từ chối với HTTP 409 Conflict.
- **TC-T2-FRND-03:** Gửi lời mời kết bạn khi đối phương đã gửi cho mình trước đó bị từ chối với HTTP 409 (yêu cầu kiểm tra lời mời nhận được).
- **TC-T2-FRND-04:** Chấp nhận lời mời kết bạn có ID không tồn tại trả về HTTP 404 Not Found.
- **TC-T2-FRND-05:** Người không phải người nhận cố tình chấp nhận lời mời kết bạn bị chặn với HTTP 403 Forbidden.

#### 7. F-07 Messages Boundaries
- **TC-T2-MSG-01:** Cố tình gửi tin nhắn cho người chưa kết bạn bị chặn với HTTP 403 Forbidden ("chỉ bạn bè mới có thể nhắn tin").
- **TC-T2-MSG-02:** Tự gửi tin nhắn cho chính mình bị từ chối với HTTP 400 Bad Request.
- **TC-T2-MSG-03:** Nội dung tin nhắn vượt quá 5.000 ký tự bị từ chối với HTTP 422.
- **TC-T2-MSG-04:** Tin nhắn có nội dung rỗng (0 ký tự) bị từ chối với HTTP 422.
- **TC-T2-MSG-05:** Phân trang lịch sử tin nhắn với `limit=1` trả về chính xác 1 tin nhắn mới nhất.

#### 8. F-08 Community Boundaries
- **TC-T2-COMM-01:** Tham số `limit` vượt quá giới hạn tối đa (50) bị chặn hoặc tự động giới hạn ở 50 bản ghi.
- **TC-T2-COMM-02:** Tham số `offset` âm (< 0) bị từ chối với HTTP 422.
- **TC-T2-COMM-03:** Bảng tin cộng đồng khi chưa có bất kỳ bài viết public nào trả về mảng rỗng `[]` an toàn.
- **TC-T2-COMM-04:** Ký ức được sửa từ `public` về `private` lập tức biến mất khỏi bảng tin cộng đồng.
- **TC-T2-COMM-05:** Khách vãng lai (không gửi Authorization header) truy cập bảng tin cộng đồng vẫn thành công với HTTP 200 OK.

#### 9. F-09 Profile Boundaries
- **TC-T2-PROF-01:** Tên hiển thị cá nhân vượt quá 80 ký tự bị từ chối với HTTP 422.
- **TC-T2-PROF-02:** Tiểu sử cá nhân vượt quá 500 ký tự bị từ chối với HTTP 422.
- **TC-T2-PROF-03:** Tên hiển thị chứa emoji và ký tự tiếng Việt có dấu đặc biệt được lưu và hiển thị đúng định dạng UTF-8.
- **TC-T2-PROF-04:** Đổi mật khẩu với mật khẩu hiện tại không chính xác bị từ chối với HTTP 400 Bad Request.
- **TC-T2-PROF-05:** Đổi mật khẩu với mật khẩu mới ngắn hơn 8 ký tự bị từ chối với HTTP 422.

#### 10. F-10 Dashboard Boundaries
- **TC-T2-DASH-01:** Tài khoản mới tạo chưa có dữ liệu nào trả về tất cả chỉ số bằng 0 và `recent_memory_title` là `null`.
- **TC-T2-DASH-02:** Tài khoản đăng ký trong ngày trả về `days_since_joined = 0` (được hiển thị là "1 ngày đồng hành" trên UI).
- **TC-T2-DASH-03:** Ký ức bị xóa không còn được tính vào tổng số `total_memories`.
- **TC-T2-DASH-04:** Mục tiêu hoàn thành tăng `goals_completed` mà không làm sai lệch tổng `total_goals`.
- **TC-T2-DASH-05:** Gửi Authorization header sai định dạng trả về HTTP 401 Unauthorized.

#### 11. F-11 AI Agent Boundaries
- **TC-T2-AI-01:** Người dùng gửi tin nhắn rỗng hoặc chỉ có khoảng trắng được xử lý êm ái, không gây lỗi JS.
- **TC-T2-AI-02:** Tin nhắn đầu vào dài bất thường (10.000 ký tự) không gây treo trình duyệt.
- **TC-T2-AI-03:** Khi lịch sử trò chuyện vượt quá 30 tin nhắn, các tin cũ nhất tự động được đẩy ra (FIFO) để bảo toàn bộ nhớ.
- **TC-T2-AI-04:** Bấm gửi liên tiếp nhanh chóng hủy bỏ các bộ đếm hẹn giờ gõ phím trước đó, không gây rò rỉ bộ nhớ.
- **TC-T2-AI-05:** Tất cả nút hành động đi kèm trong câu trả lời của AI đều dẫn đến các route hợp lệ (`/memories`, `/locket`, `/goals`, `/reflections`).

#### 12. F-12 Production Readiness Boundaries
- **TC-T2-PROD-01:** File `manifest.webmanifest` có cú pháp JSON hoàn toàn hợp lệ và đủ các trường bắt buộc.
- **TC-T2-PROD-02:** Thẻ `<meta name="description">` trong `index.html` có độ dài từ 50 đến 160 ký tự chuẩn SEO.
- **TC-T2-PROD-03:** Thẻ Open Graph image trỏ tới tệp ảnh logo thực tế tồn tại (`/trongdao.png.png`).
- **TC-T2-PROD-04:** Cấu hình CORS chấp nhận đầy đủ localhost, 127.0.0.1, các subdomain vercel.app và tên miền chính thức.
- **TC-T2-PROD-05:** Toàn bộ 13 routes trong `App.tsx` được khai báo đầy đủ, không có route bị trùng hoặc gãy liên kết.

---

### TIER 3: Cross-Feature Combinations (Kiểm Thử Kết Hợp Liên Phân Hệ)
*Quy chuẩn: Tối thiểu 15 ca kiểm thử kết hợp chéo (Pairwise Cross-Feature Tests).*

- **TC-T3-PAIR-01 (Auth + Memories):** Đăng ký tài khoản mới, tạo ký ức riêng tư, kiểm tra ký ức lập tức hiển thị trong danh sách cá nhân của tài khoản đó.
- **TC-T3-PAIR-02 (Memories + Community):** Tạo ký ức có trạng thái `public`, kiểm tra ký ức xuất hiện ngay lập tức trên bảng tin cộng đồng kèm tên tác giả.
- **TC-T3-PAIR-03 (Memories Toggle + Community Feed):** Tạo ký ức `public`, xác nhận có trên Community; đổi trạng thái thành `private` qua PATCH; xác nhận biến mất khỏi Community.
- **TC-T3-PAIR-04 (Auth + Goals + Dashboard):** Người dùng tạo 3 mục tiêu, hoàn thành 1, đánh dấu 1 đang làm; Dashboard phản ánh chính xác `total_goals=3`, `goals_completed=1`, `goals_in_progress=1`.
- **TC-T3-PAIR-05 (Auth + Reflections + Dashboard):** Người dùng tạo 2 bài suy ngẫm; kiểm tra Dashboard phản ánh đúng `total_reflections=2`.
- **TC-T3-PAIR-06 (Friends + Messages Access Control):** Người dùng A cố nhắn tin cho B bị chặn (403); A gửi kết bạn, B chấp nhận; A nhắn tin cho B thành công (201).
- **TC-T3-PAIR-07 (Messages + Realtime Unread Count):** A gửi 3 tin nhắn cho B; B kiểm tra unread count là 3; B mở tin nhắn đọc; unread count trở về 0.
- **TC-T3-PAIR-08 (Locket + Friends Interaction):** A đăng Locket chế độ `friends`; B (bạn bè) xem được trong `/lockets/friends`; C (người lạ) không xem được.
- **TC-T3-PAIR-09 (Locket + Multi-Emoji Reaction Loop):** B thả '❤️' và '🔥' vào Locket của A; A kiểm tra Locket ghi nhận đầy đủ cả 2 phản ứng cảm xúc của B.
- **TC-T3-PAIR-10 (Profile Update + Public Profile & Community Sync):** Người dùng đổi tên hiển thị từ "Tên Cũ" sang "Tên Mới"; hồ sơ công khai và các bài đăng trên Community đổi tên tác giả ngay lập tức.
- **TC-T3-PAIR-11 (Auth Password Change + Session Validation):** Đổi mật khẩu tài khoản; thử đăng nhập bằng mật khẩu cũ bị từ chối (401); đăng nhập bằng mật khẩu mới thành công (200).
- **TC-T3-PAIR-12 (Friends Unfriend + Messaging Revocation):** A và B là bạn bè và có thể nhắn tin; A gọi `DELETE /friends/{id}` hủy kết bạn; nỗ lực nhắn tin tiếp theo bị chặn với 403.
- **TC-T3-PAIR-13 (Friend Suggestions + Request Lifecycle):** A gửi lời mời kết bạn cho B; B lập tức không còn xuất hiện trong danh sách gợi ý `/friends/suggestions` của A.
- **TC-T3-PAIR-14 (Dashboard Recent Memory Title Sync):** Tạo ký ức thứ nhất "Kỷ niệm 1", sau đó tạo ký ức thứ hai "Kỷ niệm 2"; Dashboard phản ánh `recent_memory_title` là "Kỷ niệm 2".
- **TC-T3-PAIR-15 (PWA + Route Protection & Public Access):** Xác nhận các route `/`, `/login`, `/register`, `/community` mở công khai cho khách, trong khi các API cá nhân trả về 401 khi không có token.

---

### TIER 4: Real-World Application Scenarios (Kịch Bản Ứng Dụng Đời Thực Toàn Diện)
*Quy chuẩn: Tối thiểu 5 kịch bản luồng công việc người dùng hoàn chỉnh.*

#### Kịch Bản 1: Hành Trình Nhập Cuộc (Onboarding), Thiết Lập Mục Tiêu & Suy Ngẫm Chữa Lành
1. Người dùng Gen Z vào Landing Page, bấm nút "Bắt đầu ngay" chuyển hướng tới `/register`.
2. Điền form đăng ký với tên "Minh Thư", email và mật khẩu hợp lệ.
3. Đăng nhập thành công, nhận JWT token, điều hướng tới Dashboard (`/`).
4. Thiết lập mục tiêu năm mới: "Tập đệm guitar và viết bài hát đầu tay", chọn ngày mục tiêu, trạng thái ban đầu là `planned`.
5. Sau sự cố cuộc sống, viết bài suy ngẫm chữa lành với 4 trường: hoàn cảnh ("Áp lực thi cử"), cảm xúc ("Bối rối"), bài học ("Học cách lắng nghe chính mình"), lời nhắc ("Mọi chuyện rồi sẽ ổn").
6. Kiểm tra lại Dashboard: ghi nhận chính xác 1 mục tiêu, 1 bài suy ngẫm và 1 ngày đồng hành.

#### Kịch Bản 2: Kết Nối Bạn Thân & Nhắn Tin Riêng Tư Qua Lời Mời
1. Bạn "Bảo Nam" và bạn "Khánh Vy" cùng đăng ký tài khoản và đăng nhập.
2. Bảo Nam mở danh sách gợi ý bạn bè, tìm thấy trang cá nhân của Khánh Vy tại `/profile/{id}`.
3. Bảo Nam gửi lời mời kết bạn (`POST /friends/requests/{id}`).
4. Khánh Vy mở tab "Lời mời" trong `/friends`, nhìn thấy lời mời kết bạn từ Bảo Nam.
5. Khánh Vy bấm "Chấp nhận", cả hai chính thức trở thành bạn bè hai chiều trong tab "Bạn bè".
6. Bảo Nam bấm nút "Nhắn tin" (chuyển hướng `/messages?user={id}`) và gửi tin "Chào bạn, làm quen nhé!".
7. Khánh Vy nhìn thấy số thông báo tin nhắn chưa đọc tăng lên 1, mở khung chat, tin nhắn tự động chuyển sang trạng thái đã đọc và Khánh Vy gửi phản hồi.

#### Kịch Bản 3: Chia Sẻ Khoảnh Khắc Locket Hàng Ngày & Tương Tác Cảm Xúc Đa Chiều
1. Người dùng chụp ảnh hoàng hôn từ webcam/điện thoại, nén ảnh 1:1, nhập chú thích "Hoàng hôn hồ Tây bình yên ghê".
2. Xuất bản Locket với chế độ chia sẻ `friends`.
3. Locket xuất hiện ngay lập tức trong tab "Của tôi" (`/lockets/my`).
4. Bạn thân của người dùng mở tab "Bạn bè" (`/lockets/friends`), nhìn thấy khoảnh khắc hoàng hôn.
5. Bạn thân thả reaction emoji '❤️' và '✨' vào bài viết.
6. Người đăng kiểm tra lại bài viết, nhìn thấy các cảm xúc yêu thương từ bạn thân được cập nhật tức thì.
7. Cuối ngày, người dùng thực hiện xóa Locket để làm sạch feed, bài viết được xóa an toàn khỏi hệ thống.

#### Kịch Bản 4: Chia Sẻ Ký Ức Đẹp Lên Bảng Tin Cộng Đồng & Tương Tác Ẩn Danh
1. Người dùng viết nhật ký cá nhân về chuyến đi tình nguyện tại Mộc Châu ở chế độ `private`.
2. Kiểm tra xác nhận: ký ức xuất hiện trong `/memories` của người dùng nhưng không hề có trên bảng tin `/community`.
3. Sau khi chỉnh trang ảnh đẹp, người dùng bấm sửa ký ức, đính kèm URL ảnh và đổi chế độ hiển thị sang `public`.
4. Bảng tin cộng đồng `/community/feed` lập tức hiển thị câu chuyện đẹp kèm ảnh phóng to.
5. Khách vãng lai và thành viên khác đọc được câu chuyện truyền cảm hứng, chỉ thấy tên tác giả mà không lộ email hay dữ liệu cá nhân.

#### Kịch Bản 5: Quản Trị Hồ Sơ Cá Nhân, Đổi Mật Khẩu An Toàn & Tái Đăng Nhập Đa Phiên
1. Người dùng vào `/profile`, đổi tên hiển thị thành "Tuấn Kiệt ✨", cập nhật tiểu sử "Sống hết mình cho tuổi trẻ", đổi avatar sang emoji phong cách.
2. Kiểm tra thanh Topbar: user-pill lập tức cập nhật tên và ảnh mới mà không cần tải lại trang.
3. Người dùng thực hiện đổi mật khẩu bảo mật (nhập mật khẩu hiện tại và mật khẩu mới 16 ký tự).
4. Người dùng đăng xuất (xóa token khỏi `localStorage`).
5. Thử đăng nhập lại bằng mật khẩu cũ: hệ thống từ chối truy cập với lỗi 401 Unauthorized.
6. Đăng nhập lại bằng mật khẩu mới: hệ thống cấp JWT token mới và mở khóa toàn bộ dữ liệu người dùng.

---

## 4. Công Cụ & Lệnh Thực Thi Kiểm Thử (Test Execution & Commands)

Bộ kiểm thử E2E được đóng gói hoàn chỉnh trong thư mục `tests/e2e/` với runner tự động:

- **Bộ điều khiển trung tâm (Standalone Test Runner):**
  ```bash
  python tests/e2e/runner.py
  ```
- **Chạy thông qua Pytest tiêu chuẩn:**
  ```bash
  pytest tests/e2e -v
  ```
- **Chỉ chạy kịch bản đời thực (Tier 4):**
  ```bash
  pytest tests/e2e/test_tier4_scenarios.py -v
  ```
- **Chỉ chạy kiểm thử kết hợp chéo (Tier 3):**
  ```bash
  pytest tests/e2e/test_tier3_combinations.py -v
  ```

---
*Bản đặc tả đã được phê duyệt và sẵn sàng cho việc triển khai mã nguồn kiểm thử.*
