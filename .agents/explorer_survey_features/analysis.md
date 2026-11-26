# Báo Cáo Kỹ Thuật: Kiểm Tra Toàn Diện 11 Luồng Tính Năng Cốt Lõi (Core Feature Flows Audit)
**Dự án:** Nhật Ký Của Tôi – New Beginning (PWA)  
**Tác giả:** Feature Flow Explorer (Role R2 Explorer)  
**Thời gian kiểm toán:** 2026-11-26  
**Phạm vi:** Kiểm toán mã nguồn frontend (React + TypeScript + Vite) và backend (FastAPI + SQLAlchemy + SQLite) của 11 tính năng cốt lõi.

---

## 1. Tổng Quan & Ma Trận Đánh Giá Tình Trạng Tính Năng (Feature Status Matrix)

| STT | Tính năng | Route Frontend | API Backend | Trạng thái tích hợp | Các vấn đề / Khiếm khuyết chính |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | **Auth** | `/login`, `/register`, `/forgot-password` | `/api/v1/auth/*` | ⚠️ Có lỗi nhỏ & luồng điều hướng | Sai redirect sau login (`/memories` thay vì `/`); Lỗi 422 hiển thị `[object Object]`; Typo tiếng Việt trong Forgot Password |
| **2** | **Memories** | `/memories` | `/api/v1/memories` | ⚠️ Thiếu trường UI & lỗi debounce | Thiếu trường nhập/đính kèm `image_url` ở Create và Edit form; Debounce tìm kiếm bị vô hiệu hóa gây gọi API trùng lặp |
| **3** | **Reflections** | `/reflections` | `/api/v1/reflections` | ✅ Hoàn chỉnh, lỗi UX nhỏ | Luồng 4 trường + ảnh hoạt động chuẩn; Thiếu sự kiện phím `Escape` để đóng modal Lightbox |
| **4** | **Goals** | `/goals` | `/api/v1/goals` | ⚠️ Thiếu tính năng yêu cầu | Thiếu hoàn toàn bộ lọc theo trạng thái (`filter by status`) trên cả UI và API backend; Luồng 3 trạng thái một chiều, không cho quay lại `planned` |
| **5** | **Locket** | `/locket` | `/api/v1/lockets/*` | ⚠️ Thiếu trường dữ liệu UI | Khung Publish ảnh thiếu ô nhập `caption` (dù state và backend có); Thiếu tab "Công khai" độc lập; Thiếu phím `Escape` cho lightbox |
| **6** | **Friends** | `/friends` | `/api/v1/friends/*` | ⚠️ Thiếu bảo vệ route & nút hành động | Chưa bọc `RequireUser` gây lỗi 401 khi chưa đăng nhập; Thiếu nút "Hủy kết bạn" (Unfriend) trên UI dù API đã có |
| **7** | **Messages** | `/messages` | `/api/v1/messages/*` | ⚠️ Lỗi liên kết & realtime sync | Lỗi mismatch query param từ Profile (`?userId=` vs `?user=`); Thiếu dispatch `nb_messages_updated` khiến badge topbar không cập nhật tức thì; Chưa bọc `RequireUser` |
| **8** | **Community** | `/community` | `/api/v1/community/feed` | ✅ Tốt, giới hạn phân trang | Bảng tin hiển thị đúng bài public; Cố định 20 bài (chưa có nút "Tải thêm") |
| **9** | **Profile** | `/profile`, `/profile/:userId` | `/api/v1/profile`, `/api/v1/auth/change-password` | ⚠️ Lỗi navigation | Nút "Nhắn tin" dùng query `?userId=` làm gãy luồng điều hướng sang Messages; Cập nhật user-pill topbar realtime hoạt động tốt |
| **10** | **Dashboard** | `/` (khi đã login) | `/api/v1/stats/dashboard` | ✅ Tốt, luồng mượt mà | Thống kê số liệu, ngày đồng hành và lối tắt nhanh hoạt động chính xác; Chưa có lối tắt nhanh tới Locket & Bạn bè |
| **11** | **AI Agent** | Popup & Floating FAB | Client-side rule agent | ❌ Lỗi chặn luồng mở popup | Nút "Trò chuyện cùng AI Agent" trên Landing Page bấm KHÔNG mở popup do thiếu listener event `open-ai-agent` |

---

## 2. Chi Tiết Kiểm Toán Từng Tính Năng

---

### Feature 1: Auth (`/login`, `/register`, `/forgot-password`)

#### Mã nguồn liên quan:
- Frontend: `frontend/src/components/AuthPage.tsx`, `frontend/src/components/ForgotPassword.tsx`, `frontend/src/api.ts`
- Backend: `backend/app/api/v1/auth.py`, `backend/app/schemas.py`, `backend/app/security.py`

#### Quan sát thực tế & Luồng kiểm tra:
1. **Validation & Lưu trữ Token:**
   - Đăng ký kiểm tra `display_name` (1–80 ký tự), `email` hợp lệ, `password` (8–128 ký tự).
   - Token JWT được lưu vào `localStorage` với key `'nb_token'` qua hàm `setToken(token.access_token)` (`frontend/src/api.ts:7-13`).
   - Gọi `GET /api/v1/auth/me` để lấy thông tin `User` và lưu vào state `App.tsx:27`.

2. **Khiếm khuyết & Lỗi cụ thể:**
   - **Vấn đề 1.1: Điều hướng sau khi đăng nhập sai đích đến**
     - **Vị trí:** `frontend/src/components/AuthPage.tsx:47`
     ```tsx
     addToast(mode === 'login' ? 'Chào mừng bạn trở lại!' : 'Tài khoản đã được tạo thành công!', 'success')
     navigate('/memories')
     ```
     - **Tác động:** Yêu cầu nghiệm thu R2 ghi rõ: *"redirect sau đăng nhập về `/`"*. Hiện tại người dùng đăng nhập xong bị đưa sang `/memories` thay vì Dashboard trang chủ (`/`).
     - **Đề xuất khắc phục:** Đổi thành `navigate('/')`.

   - **Vấn đề 1.2: Lỗi Pydantic 422 hiển thị dạng `[object Object]`**
     - **Vị trí:** `frontend/src/api.ts:41`
     ```ts
     const body = await response.json().catch(() => ({}))
     if (!response.ok) throw new Error(body.detail || 'Có lỗi xảy ra. Vui lòng thử lại.')
     ```
     - **Nguyên nhân:** Khi backend FastAPI trả về mã 422 (Unprocessable Entity do Pydantic validation error), trường `body.detail` là một danh sách object `[{ loc: [...], msg: "...", type: "..." }]`. Trong JavaScript, `new Error(body.detail)` sẽ ép kiểu mảng object thành chuỗi `"[object Object]"`. Người dùng nhìn thấy lỗi `[object Object]` trên giao diện thay vì nội dung lỗi chi tiết.
     - **Đề xuất khắc phục:** Format `body.detail` nếu là mảng:
     ```ts
     const message = typeof body.detail === 'string'
       ? body.detail
       : Array.isArray(body.detail)
         ? body.detail.map((e: any) => e.msg || JSON.stringify(e)).join(', ')
         : 'Có lỗi xảy ra. Vui lòng thử lại.'
     if (!response.ok) throw new Error(message)
     ```

   - **Vấn đề 1.3: Lỗi chính tả tiếng Việt trong màn hình Forgot Password**
     - **Vị trí:** `frontend/src/components/ForgotPassword.tsx:75`
     ```tsx
     <p className="muted">
       Mật khẩu đã được cập nhât, quay về trang đăng nhập
     </p>
     ```
     - Chữ "cập nhât" thiếu dấu nặng ("cập nhật").

---

### Feature 2: Memories (`/memories`)

#### Mã nguồn liên quan:
- Frontend: `frontend/src/components/MemoriesPage.tsx`
- Backend: `backend/app/api/v1/memories.py`, `backend/app/models/memory.py`, `backend/app/schemas.py`

#### Quan sát thực tế & Luồng kiểm tra:
1. **API Endpoints:**
   - `GET /api/v1/memories`: Hỗ trợ phân trang `limit`, `offset`, lọc `search`, `visibility`, `from_date`, `to_date`.
   - `POST /api/v1/memories`: Tạo ký niệm, gán `user_id = current_user.id`.
   - `PATCH /api/v1/memories/{memory_id}`: Sửa ký niệm (kiểm tra `user_id == current_user.id`).
   - `DELETE /api/v1/memories/{memory_id}`: Xóa với HTTP 204.
   - Database schema: Model `Memory` có cột `image_url` (Text, nullable). Backend có cơ chế tự động migration `ALTER TABLE memories ADD COLUMN image_url TEXT DEFAULT NULL` nếu bảng cũ chưa có cột này.

2. **Khiếm khuyết & Lỗi cụ thể:**
   - **Vấn đề 2.1: Thiếu trường nhập hoặc đính kèm `image_url` trong Form Tạo & Sửa**
     - **Vị trí:** `frontend/src/components/MemoriesPage.tsx:24-29` (state), dòng 181-228 (Form tạo), dòng 272-323 (Form sửa).
     - **Tác động:** Yêu cầu nghiệm thu ghi rõ: *"Memories (`/memories`): CRUD hoàn chỉnh — tạo (title + content + optional image_url + visibility)"*. Trên giao diện thẻ (`data-card`, dòng 327–348) và modal phóng to (`lightboxMemory`, dòng 390–425) đã có sẵn widget hiển thị ảnh `item.image_url`. Tuy nhiên, trong cả form tạo lẫn form sửa đều KHÔNG hề có ô nhập URL ảnh hoặc nút tải ảnh! Người dùng không có cách nào thêm ảnh cho kỷ niệm của mình từ trang này.
     - **Đề xuất khắc phục:** Thêm input/file-picker cho ảnh tương tự như đã làm bên `ReflectionsPage.tsx` hoặc ô nhập `image_url`.

   - **Vấn đề 2.2: Lỗi Debounce Search kích hoạt gọi API kép liên tục**
     - **Vị trí:** `frontend/src/components/MemoriesPage.tsx:56-83`
     ```tsx
     const load = useCallback(async (append = false, offset = 0) => { ... }, [search, filterVis])

     useEffect(() => {
       if (user) void load()
     }, [user, load])

     /* debounced search */
     useEffect(() => {
       if (!user) return
       const t = setTimeout(() => load(), 300)
       return () => clearTimeout(t)
     }, [search, filterVis])
     ```
     - **Nguyên nhân:** Do `load` đưa `search` và `filterVis` vào dependency array của `useCallback`, mỗi lần người dùng gõ 1 ký tự, hàm `load` thay đổi tham chiếu ngay lập tức. Điều này kích hoạt ngay `useEffect` ở dòng 73 (gửi request ngay lập tức không có debounce), VÀ đồng thời `useEffect` ở dòng 80 cũng đặt hẹn giờ gửi request sau 300ms! Kết quả là mỗi phím bấm đều tạo ra ít nhất 2 request chồng chéo tới backend.
     - **Đề xuất khắc phục:** Tách việc load ban đầu và load khi search/filter thay đổi; không đưa biến đang debounce vào dependency của `load`.

---

### Feature 3: Reflections (`/reflections`)

#### Mã nguồn liên quan:
- Frontend: `frontend/src/components/ReflectionsPage.tsx`
- Backend: `backend/app/api/v1/reflections.py`, `backend/app/models/reflection.py`, `backend/app/schemas.py`

#### Quan sát thực tế & Luồng kiểm tra:
1. **CRUD Flow:**
   - 4 trường cốt lõi: `situation` (tình huống, required, max 160 ký tự), `feelings` (cảm xúc), `lesson` (bài học), `closure_note` (lời nhắc đặt xuống).
   - Đính kèm ảnh: Hỗ trợ chụp/chọn ảnh từ máy, nén tự động qua `compressImageDataUrl` (canvas 1080px, quality 0.85).
   - Gửi `POST /reflections` với payload JSON.
   - Sửa ghi chép qua `PATCH /reflections/{item_id}`.
   - Xóa ghi chép với `ConfirmDialog` qua `DELETE /reflections/{item_id}`.
   - Giao diện thẻ hiển thị rõ ràng từng mục và có widget ảnh bấm phóng to lightbox.

2. **Khiếm khuyết nhỏ:**
   - **Vấn đề 3.1: Thiếu phím tắt `Escape` để đóng modal Lightbox**
     - **Vị trí:** `frontend/src/components/ReflectionsPage.tsx:35-37`, 340-367
     - So với `MemoriesPage.tsx:48-54` và `CommunityPage.tsx:20-26`, `ReflectionsPage.tsx` quên không gắn sự kiện `window.addEventListener('keydown', e => { if (e.key === 'Escape') setLightboxItem(null) })`. Người dùng phải click vào dấu X hoặc overlay mới đóng được ảnh.

---

### Feature 4: Goals (`/goals`)

#### Mã nguồn liên quan:
- Frontend: `frontend/src/components/GoalsPage.tsx`
- Backend: `backend/app/api/v1/goals.py`, `backend/app/models/goal.py`, `backend/app/schemas.py`

#### Quan sát thực tế & Luồng kiểm tra:
1. **CRUD & Date Picker:**
   - Form tạo có `title`, `description`, `target_date` (`<input type="date">`), và ảnh tầm nhìn (`image_url`).
   - Xóa mục tiêu có confirm dialog.

2. **Khiếm khuyết & Lỗi cụ thể:**
   - **Vấn đề 4.1: Thiếu tính năng Lọc theo trạng thái (Filter by status) ở cả Frontend lẫn Backend**
     - **Vị trí:** `frontend/src/components/GoalsPage.tsx:229-234` và `backend/app/api/v1/goals.py:14-20`.
     - **Tác động:** Yêu cầu R2 nêu rõ: *"Goals (`/goals`): CRUD — workflow 3 trạng thái `planned → in_progress → completed`; date picker; filter theo status."*
     - Tuy nhiên:
       - Trong `backend/app/api/v1/goals.py`, hàm `list_goals` chỉ nhận `limit` và `offset`, hoàn toàn không có tham số `status: str | None = Query(default=None)`.
       - Trong `frontend/src/components/GoalsPage.tsx`, thanh tiêu đề danh sách không có tab hay dropdown lọc trạng thái nào (như "Tất cả", "Dự định", "Đang làm", "Hoàn thành").
     - **Đề xuất khắc phục:** 
       1. Thêm `status: str | None = Query(default=None)` vào API backend và filter `Goal.status == status` nếu có.
       2. Thêm thanh tab/pill filter trên giao diện `GoalsPage.tsx`.

   - **Vấn đề 4.2: Workflow 3 trạng thái bị khóa 1 chiều, không thể quay về `planned`**
     - **Vị trí:** `frontend/src/components/GoalsPage.tsx:328-339`
     ```tsx
     <div className="goal-actions" style={{ marginTop: 14 }}>
       {item.status !== 'in_progress' && (
         <button className="button small secondary" onClick={() => void updateStatus(item, 'in_progress')}>
           <Clock size={13} /> Đang thực hiện
         </button>
       )}
       {item.status !== 'completed' && (
         <button className="button small primary" onClick={() => void updateStatus(item, 'completed')}>
           <CheckCircle2 size={13} /> Đánh dấu hoàn thành ✓
         </button>
       )}
     </div>
     ```
     - Khi mục tiêu đã chuyển sang `in_progress` hoặc `completed`, không có nút nào cho phép người dùng chuyển trạng thái về lại `planned` (Dự định). Trong form Edit (dòng 243–294) cũng không có trường chọn trạng thái.
     - **Đề xuất khắc phục:** Bổ sung tùy chọn chuyển về `planned` hoặc đưa dropdown status vào form sửa.

---

### Feature 5: Locket (`/locket`)

#### Mã nguồn liên quan:
- Frontend: `frontend/src/components/LocketPage.tsx`, `frontend/src/api.ts`
- Backend: `backend/app/api/v1/lockets.py`, `backend/app/models/locket.py`, `backend/app/schemas.py`

#### Quan sát thực tế & Luồng kiểm tra:
1. **Camera Capture & Upload:**
   - Sử dụng webcam trực tiếp với 3 tầng fallback (`navigator.mediaDevices.getUserMedia`).
   - Có cơ chế mirror camera trước, chớp flash mô phỏng máy ảnh cơ, crop khung hình vuông 1:1, nén JPEG client-side.
   - Hỗ trợ kéo thả (drag & drop) ảnh hoặc chọn file từ máy khi thiết bị không có webcam.
   - API `POST /lockets` nhận payload `{ image_url, caption, visibility }`.
   - Emoji reactions: Optimistic UI cập nhật tức thì, gọi `POST /lockets/{id}/react`.
   - Xóa khoảnh khắc: `DELETE /lockets/{id}` kèm ConfirmDialog.

2. **Khiếm khuyết & Lỗi cụ thể:**
   - **Vấn đề 5.1: Mất trường nhập Caption (Chú thích) trong Form xuất bản Locket**
     - **Vị trí:** `frontend/src/components/LocketPage.tsx:1466-1516`
     - **Nguyên nhân:** State `caption` và hàm cập nhật đã được khai báo ở dòng 42 (`const [caption, setCaption] = useState('')`), hàm `handleSendLocket` gửi `caption.trim()`, và thẻ hiển thị Locket có in caption `“{item.caption}”`. Tuy nhiên, trong khối giao diện xuất bản ảnh (`locket-publish-box`, dòng 1466–1516), lập trình viên chỉ vẽ phần chọn chế độ hiển thị (`locket-vis-selector`) và 2 nút "Chụp lại / Gửi Locket", hoàn toàn bỏ quên thẻ `<input>` hoặc `<textarea>` cho `caption`! Người dùng không có cách nào gõ chú thích cho ảnh Locket của mình.
     - **Đề xuất khắc phục:** Bổ sung ô nhập `<input placeholder="Viết chú thích cho khoảnh khắc này..."/>` vào trước khối `locket-vis-selector`.

   - **Vấn đề 5.2: Khác biệt cấu trúc Tab hiển thị**
     - Yêu cầu R2: *"3 tabs (My / Friends / Public)"*.
     - Thực tế trong code: 3 tab hiện tại là "Tất cả" (`all`), "Bạn bè" (`friends`), "Của tôi" (`my`). Tab `all` hiển thị tổng hợp cả của mình, bạn bè và bài công khai. Để sát với yêu cầu, tab "Tất cả" có thể được làm rõ là bao gồm Public hoặc bổ sung filter `public`.

---

### Feature 6: Friends (`/friends`)

#### Mã nguồn liên quan:
- Frontend: `frontend/src/components/FriendsPage.tsx`
- Backend: `backend/app/api/v1/friends.py`, `backend/app/models/friend.py`

#### Quan sát thực tế & Luồng kiểm tra:
1. **4 Tabs & Đồng bộ dữ liệu:**
   - 4 tab: "Bạn bè", "Lời mời", "Gợi ý", "Đã gửi".
   - Tải đồng thời 4 danh sách bằng `Promise.all` (`fetchFriends`, `fetchFriendRequests`, `fetchSentFriendRequests`, `fetchFriendSuggestions`).
   - Mọi hành động (Gửi lời mời, Chấp nhận, Từ chối, Hủy yêu cầu) đều gọi `await loadData()` làm mới ngay lập tức cả 4 danh sách.
   - Nút "Xem trang cá nhân" ở cả 4 tab đều điều hướng đúng tới `/profile/:id` (dòng 417, 481, 522, 571).
   - Nút "Nhắn tin" điều hướng đúng sang `/messages?user=${friend.id}`.

2. **Khiếm khuyết & Lỗi cụ thể:**
   - **Vấn đề 6.1: Chưa bọc `RequireUser` bảo vệ trang**
     - **Vị trí:** `frontend/src/App.tsx:56` và `frontend/src/components/FriendsPage.tsx:54`
     - `FriendsPage` không nhận prop `user` và không bọc `<RequireUser>`. Nếu người dùng chưa đăng nhập gõ trực tiếp URL `/friends`, trình duyệt sẽ bắn 4 request API cùng lúc, tất cả trả về lỗi 401 Unauthorized, và trang hiển thị banner lỗi đỏ lòm thay vì hiển thị giao diện khóa yêu cầu đăng nhập như các trang khác.
     - **Đề xuất khắc phục:** Truyền prop `user` từ `App.tsx` và bọc component bằng `<RequireUser user={user}>`.

   - **Vấn đề 6.2: Thiếu nút "Hủy kết bạn" (Unfriend) trên giao diện Bạn bè**
     - **Vị trí:** `frontend/src/components/FriendsPage.tsx:405-422`
     - Backend có sẵn endpoint `@router.delete("/{user_id}")` và `api.ts` có hàm `removeFriend(userId)`. Tuy nhiên, trong tab "Bạn bè", thẻ người dùng chỉ có nút "Nhắn tin" và "Xem trang cá nhân", không có nút hoặc menu để hủy kết bạn khi không còn muốn kết nối.

---

### Feature 7: Messages (`/messages`)

#### Mã nguồn liên quan:
- Frontend: `frontend/src/components/MessagesPage.tsx`, `frontend/src/components/Layout.tsx`
- Backend: `backend/app/api/v1/messages.py`, `backend/app/models/message.py`

#### Quan sát thực tế & Luồng kiểm tra:
1. **Hội thoại & Gửi tin nhắn:**
   - Tải danh sách hội thoại qua `GET /api/v1/messages/conversations`.
   - Chọn bạn chat tải tin nhắn qua `GET /api/v1/messages/{userId}`, backend tự động đánh dấu các tin nhận được thành đã đọc (`read_at = now`).
   - Gửi tin nhắn qua `POST /api/v1/messages/{userId}`.
   - Hỗ trợ chuông âm thanh Web Audio API (`playMessageChime`) và web push notification.

2. **Khiếm khuyết & Lỗi cụ thể:**
   - **Vấn đề 7.1: Thiếu phát tín hiệu `nb_messages_updated` khiến Badge thông báo trên Topbar không cập nhật tức thì**
     - **Vị trí:** `frontend/src/components/Layout.tsx:105-113` và `frontend/src/components/MessagesPage.tsx:200-269`
     - Trong `Layout.tsx`, header lắng nghe sự kiện:
       ```ts
       window.addEventListener('nb_messages_updated', handleMessagesUpdated)
       ```
     - Tuy nhiên, trong toàn bộ `MessagesPage.tsx`, khi người dùng mở tin nhắn mới để đọc hoặc gửi tin nhắn thành công, code KHÔNG HỀ gọi `window.dispatchEvent(new Event('nb_messages_updated'))`! Do đó, số tin chưa đọc màu đỏ trên thanh topbar không bao giờ giảm ngay lúc đọc tin, mà phải đợi polling ngầm 5 giây sau mới tự giảm.
     - **Đề xuất khắc phục:** Gọi `window.dispatchEvent(new Event('nb_messages_updated'))` ngay sau khi load messages thành công.

   - **Vấn đề 7.2: Mismatch tham số query URL dẫn từ Profile sang Messages**
     - **Vị trí:** `frontend/src/components/ProfilePage.tsx:292` và `frontend/src/components/MessagesPage.tsx:172`
     - Trong `ProfilePage.tsx`: nút "Nhắn tin trò chuyện" trỏ tới `<Link to={`/messages?userId=${targetUserId}`}>`.
     - Trong `MessagesPage.tsx`: code lại đọc bằng `const userId = searchParams.get('user')`.
     - Vì một bên đặt tên là `userId` còn một bên tìm `user`, khi người dùng bấm "Nhắn tin" từ trang cá nhân bạn bè, trang tin nhắn mở ra nhưng KHÔNG hề tự động chọn bạn chat đó!
     - **Đề xuất khắc phục:** Sửa `ProfilePage.tsx` thành `?user=${targetUserId}`, đồng thời trong `MessagesPage.tsx` hỗ trợ cả 2: `searchParams.get('user') || searchParams.get('userId')`.

   - **Vấn đề 7.3: Chưa bọc `RequireUser`**
     - Giống `FriendsPage`, trang `/messages` không được bọc `RequireUser` trong `App.tsx`.

---

### Feature 8: Community (`/community`)

#### Mã nguồn liên quan:
- Frontend: `frontend/src/components/CommunityPage.tsx`
- Backend: `backend/app/api/v1/community.py`

#### Quan sát thực tế & Luồng kiểm tra:
1. **Public Feed & Trải nghiệm:**
   - Endpoint `GET /api/v1/community/feed` truy vấn `Memory.visibility == "public"`, joined với `Memory.owner`.
   - Trả về danh sách an toàn, không lộ thông tin nhạy cảm của người dùng (chỉ có `author` là display_name).
   - Thẻ bài viết hiển thị ảnh đính kèm (nếu có), có nút bấm phóng to lightbox, có lắng nghe phím `Escape` để đóng lightbox.
   - Trang công khai hoàn toàn, không bắt buộc đăng nhập để xem.

2. **Giới hạn / Lưu ý:**
   - Danh sách đang cố định ở 20 bài viết mới nhất (chưa có nút "Tải thêm" / phân trang vô tận).

---

### Feature 9: Profile (`/profile` và `/profile/:userId`)

#### Mã nguồn liên quan:
- Frontend: `frontend/src/components/ProfilePage.tsx`, `frontend/src/components/Layout.tsx`
- Backend: `backend/app/api/v1/profile.py`, `backend/app/api/v1/auth.py`

#### Quan sát thực tế & Luồng kiểm tra:
1. **Xem & Chỉnh sửa hồ sơ:**
   - Xem hồ sơ riêng (`GET /profile`) hoặc hồ sơ công khai bạn bè (`GET /profile/{userId}`).
   - Cho phép đổi `display_name`, `bio`, tải ảnh đại diện lên hoặc chọn trong kho emoji preset.
   - Đổi mật khẩu qua `POST /auth/change-password` với form kiểm tra mật khẩu cũ, mật khẩu mới tối thiểu 8 ký tự và khớp nhau.

2. **Cập nhật Topbar User-Pill Realtime:**
   - Khi lưu hồ sơ thành công ở dòng 197: `if (onUserUpdate) onUserUpdate(updated)`.
   - Hàm `setUser` của `App.tsx` được gọi, truyền `user` mới vào `<Layout user={user}>`.
   - Trong `Layout.tsx:190-203`, user-pill lập tức đổi ảnh và tên mới mà không cần F5 trình duyệt. Tính năng này hoạt động cực kỳ mượt mà và chuẩn xác.

3. **Khiếm khuyết:**
   - Bug liên kết sang Messages đã phân tích ở Feature 7 (dòng 292: `?userId=` thay vì `?user=`).

---

### Feature 10: Dashboard (Trang chủ khi đăng nhập)

#### Mã nguồn liên quan:
- Frontend: `frontend/src/components/HomePage.tsx:18-191`
- Backend: `backend/app/api/v1/stats.py`

#### Quan sát thực tế & Luồng kiểm tra:
1. **Dữ liệu thống kê (`GET /api/v1/stats/dashboard`):**
   - Trả về: `total_memories`, `total_reflections`, `total_goals`, `goals_completed`, `goals_in_progress`, `recent_memory_title`, `days_since_joined`.
   - Backend tính toán số ngày đồng hành `days_since_joined` chuẩn xác theo UTC. Nếu ngày đầu tiên (0 ngày), frontend hiển thị thành "1 Ngày đồng hành" rất tâm lý.
   - Thẻ kỷ niệm gần đây nhất hiển thị trích dẫn và liên kết trực tiếp tới `/memories`.
   - Các ô lối tắt nhanh (Quick Actions) điều hướng chính xác tới Ký ức, Nhìn lại, Mục tiêu, Cộng đồng.

---

### Feature 11: AI Agent (Trợ Lý Đồng Hành)

#### Mã nguồn liên quan:
- Frontend: `frontend/src/components/AIAgentAssistant.tsx`, `frontend/src/components/HomePage.tsx:443-445, 792`

#### Quan sát thực tế & Luồng kiểm tra:
1. **Kiến trúc & Tối ưu:**
   - Chạy hoàn toàn bằng intent matching chuyên sâu, phản hồi thấu cảm phù hợp với độ tuổi Gen Z (16–22 tuổi).
   - Bộ nhớ hội thoại giới hạn `MAX_MESSAGES = 30` tránh memory leak hoặc tràn token.
   - Nút thu gọn / làm mới hội thoại giải phóng timer đầy đủ.
   - Giao diện popover không dùng backdrop đen, không che khuất màn hình chính.

2. **Khiếm khuyết chặn luồng (Broken Trigger):**
   - **Vấn đề 11.1: Bấm nút "Trò chuyện cùng AI Agent" trên Landing Page không mở popup**
     - **Vị trí:** `frontend/src/components/HomePage.tsx:443-445` và `frontend/src/components/AIAgentAssistant.tsx:60-120`
     - Trong `HomePage.tsx`, khi người dùng bấm nút ở Concept 3:
       ```ts
       const handleOpenAIAgent = () => {
         window.dispatchEvent(new CustomEvent('open-ai-agent'))
       }
       ```
     - Nhưng trong component `AIAgentAssistant.tsx`, **hoàn toàn KHÔNG có sự kiện `addEventListener('open-ai-agent', ...)`**!
     - Kết quả: Khi người dùng bấm nút "Trò chuyện cùng AI Agent" trên Landing Page, hoàn toàn không có gì xảy ra! Popup chỉ có thể mở nếu bấm vào nút tròn nổi (FAB) ở góc dưới phải.
     - **Đề xuất khắc phục:** Thêm listener vào `AIAgentAssistant.tsx`:
       ```tsx
       useEffect(() => {
         const handleOpen = () => setIsOpen(true)
         window.addEventListener('open-ai-agent', handleOpen)
         return () => window.removeEventListener('open-ai-agent', handleOpen)
       }, [])
       ```

---

## 3. Tổng Hợp Các Lỗi & Đề Xuất Khắc Phục (Actionable Remediation Summary)

| ID | File | Dòng | Loại lỗi | Chi tiết lỗi | Đề xuất sửa chữa |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **BUG-01** | `frontend/src/components/AuthPage.tsx` | 47 | Điều hướng | Sau login điều hướng sang `/memories` thay vì `/` | Đổi `navigate('/memories')` thành `navigate('/')` |
| **BUG-02** | `frontend/src/api.ts` | 41 | Xử lý lỗi API | 422 validation error trả về mảng object bị ép kiểu thành `[object Object]` | Parse `body.detail` nếu là mảng thì map lấy `.msg` nối chuỗi |
| **BUG-03** | `frontend/src/components/MemoriesPage.tsx` | 24-29, 181-228 | Thiếu tính năng | Form tạo & sửa không có trường ảnh `image_url` | Thêm input/uploader `image_url` |
| **BUG-04** | `frontend/src/components/MemoriesPage.tsx` | 56-83 | Hiệu năng / Bug | Debounce tìm kiếm bị vô hiệu hóa do `load` đổi tham chiếu liên tục | Bỏ `search` khỏi dependency của `load`, chỉ debounce gọi `load()` |
| **BUG-05** | `backend/app/api/v1/goals.py` & `GoalsPage.tsx` | 14-20 & 229 | Thiếu tính năng R2 | Thiếu lọc theo trạng thái (`filter by status`) trên cả API lẫn UI | Bổ sung query param `status` trên backend và UI tab filter |
| **BUG-06** | `frontend/src/components/GoalsPage.tsx` | 328-339 | Hạn chế UI | Không thể chuyển mục tiêu về lại trạng thái `planned` | Thêm action hoặc dropdown đổi trạng thái về `planned` |
| **BUG-07** | `frontend/src/components/LocketPage.tsx` | 1466-1516 | Thiếu trường UI | Màn hình gửi ảnh Locket thiếu ô nhập `caption` | Thêm thẻ `<input>` chú thích ảnh trước khi gửi |
| **BUG-08** | `frontend/src/components/ProfilePage.tsx` | 292 | Gãy luồng link | Nút nhắn tin dùng `?userId=` thay vì `?user=` | Sửa thành `?user=${targetUserId}` |
| **BUG-09** | `frontend/src/components/MessagesPage.tsx` | 200-269 | Đồng bộ UI | Đọc/gửi tin nhắn không dispatch `nb_messages_updated` khiến topbar không cập nhật số tin chưa đọc tức thì | Thêm `window.dispatchEvent(new Event('nb_messages_updated'))` |
| **BUG-10** | `frontend/src/components/AIAgentAssistant.tsx` | 60-120 | Broken Event | Không lắng nghe custom event `open-ai-agent` từ landing page | Thêm `window.addEventListener('open-ai-agent', () => setIsOpen(true))` |
| **BUG-11** | `frontend/src/App.tsx` & `FriendsPage.tsx`, `MessagesPage.tsx` | 56, 57 | Bảo vệ Route | Thiếu `<RequireUser>` khiến vào trang khi chưa login bị 401 lỗi đỏ | Thêm wrapper `<RequireUser user={user}>` |
| **BUG-12** | `frontend/src/components/ReflectionsPage.tsx` & `GoalsPage.tsx` | 340, 355 | Phím tắt UX | Modal Lightbox thiếu lắng nghe phím `Escape` để đóng ảnh | Thêm listener phím `Escape` giống MemoriesPage |

---
*Báo cáo được hoàn thành và sẵn sàng cho giai đoạn Remediation / Implementation.*
