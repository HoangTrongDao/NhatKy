# Original User Request

## 2026-11-26T06:02:34Z

Dự án "Nhật Ký Của Tôi – New Beginning" là nền tảng PWA cộng đồng dành cho Gen Z Việt Nam (16–22 tuổi) để lưu ký ức, nhật ký cảm xúc, mục tiêu, kết nối bạn bè qua Locket và nhắn tin riêng tư. Cần tổng rà soát, sửa lỗi và hoàn thiện toàn bộ hệ thống để chuẩn bị deploy lên môi trường production với tên miền .com chính thức.

Working directory: `e:\new_beginning_fullstack\new_beginning_fullstack`

Integrity mode: development

---

## Context — Cấu trúc dự án

- **Frontend**: React + TypeScript + Vite (PWA), `frontend/src/styles.css` (~206KB, ~12.400 dòng), 19 component files trong `frontend/src/components/`
- **Backend**: Python + FastAPI + SQLAlchemy, SQLite (`backend/new_beginning.db`), API tại `backend/app/api/v1/`
- **Live (staging)**: `nhat-ky-alpha.vercel.app`
- **Routes hiện có**: `/`, `/login`, `/register`, `/forgot-password`, `/memories`, `/reflections`, `/goals`, `/locket`, `/friends`, `/messages`, `/community`, `/profile`, `/profile/:userId`
- **Build command**: `cd frontend && npm run build` (tsc -b && vite build)

---

## Requirements

### R1. Sửa giao diện & UI/UX (Ưu tiên 1)

**R1a. QR Code Component — Xóa hoặc sửa**

Trong `frontend/src/components/HomePage.tsx`, component `BrandQRCode` (dòng ~194–287) hiển thị một SVG QR code trang trí không quét được vì chưa có URL thật. Chức năng này không hoạt động với người dùng thực.

Yêu cầu: Xóa hoàn toàn component `BrandQRCode` và mọi chỗ dùng nó (`<BrandQRCode />` ở dòng ~1074). Thay thế vị trí đó trong section "Tải Ứng Dụng Trong 3 Giây" bằng một visual phù hợp không phải QR code (ví dụ: danh sách lợi ích PWA với icons, animated install prompt mockup, hoặc một card đơn giản nhắc người dùng "Nhấn nút Cài Đặt" với mũi tên). Căn chỉnh lại bố cục `app-download-grid` cho cân đối sau khi xóa.

**R1b. Landing Page toàn diện**

Rà soát toàn bộ trang landing (component `Landing` trong `HomePage.tsx`, ~467–1205 dòng) khi người dùng chưa đăng nhập:
- Đảm bảo 3 concept layouts (Concept Switcher Pill) chuyển đổi mượt mà, không lỗi JS
- CTA nút "Đăng ký / Bắt đầu ngay" dẫn đến `/register` và hiển thị form đúng
- Không có layout bị vỡ trên mobile 375px (không horizontal scroll)
- Section marquee, feature grid, 3 cột tính năng hiển thị đúng

**R1c. Responsive & Layout tổng thể**

- Topbar navigation (đã redesign sang 3-zone layout với `nav-island-center` trong `Layout.tsx`): hiển thị đúng trên desktop ≥991px, ẩn đúng trên tablet/mobile, mobile drawer hoạt động
- Kiểm tra tất cả 13 routes: không có overflow ngang trên viewport 375px
- Rà soát `styles.css` tìm CSS rules xung đột hoặc hardcoded values rõ ràng sai

### R2. Kiểm tra toàn bộ tính năng & Luồng hoạt động (Ưu tiên 2)

Rà soát code và sửa lỗi (nếu có) cho từng tính năng:

**Auth** (`/login`, `/register`, `/forgot-password`): Form validation, error messages rõ, redirect sau đăng nhập về `/`, token lưu localStorage đúng.

**Memories** (`/memories`): CRUD hoàn chỉnh — tạo (title + content + optional image_url + visibility), xem list, sửa inline/modal, xóa với confirm dialog. API: `GET /memories`, `POST /memories`, `PATCH /memories/{id}`, `DELETE /memories/{id}`.

**Reflections** (`/reflections`): CRUD — 4 trường (situation, feelings, lesson, closure_note) + optional image. Form submit đúng, hiển thị đúng.

**Goals** (`/goals`): CRUD — workflow 3 trạng thái `planned → in_progress → completed`; date picker; filter theo status.

**Locket** (`/locket`): Camera capture → upload base64 → `POST /lockets` → feed hiển thị; reaction emoji `POST /lockets/{id}/react`; xóa `DELETE /lockets/{id}`; 3 tabs My/Friends/Public.

**Friends** (`/friends`): 4 tabs (Bạn bè, Lời mời, Gợi ý, Đã gửi) — tất cả API calls đúng, tabs cập nhật sau action, nút "Xem trang cá nhân" link đến `/profile/:id` đúng.

**Messages** (`/messages`): Conversation list, gửi tin nhắn, unread badge trong topbar cập nhật, điều hướng từ Friends sang Messages đúng (`?user=<id>`).

**Community** (`/community`): Feed public memories hiển thị đúng.

**Profile** (`/profile` và `/profile/:userId`): Xem profile, chỉnh sửa display_name/bio/avatar_url, đổi mật khẩu — cập nhật realtime trong topbar user-pill sau khi lưu.

**Dashboard** (trang chủ khi đăng nhập): Stats đúng (total memories, reflections, goals, days joined từ `GET /stats/dashboard`), quick links đến đúng trang.

**AI Agent**: Popup mở từ button "Trò chuyện với AI" trên landing page và floating button không gây lỗi JS.

Với mỗi tính năng: sửa bất kỳ lỗi console error, broken API call, missing error handling, hoặc UI state không nhất quán tìm thấy.

### R3. Tối ưu trước khi lên Production (Ưu tiên 3)

**R3a. Biến môi trường & Hardcoded URLs**

- Tìm mọi hardcoded URL `nhat-ky-alpha.vercel.app` trong source code (ngoài comment) và thay bằng `import.meta.env.VITE_APP_URL` hoặc comment `// TODO: update to production domain`
- Kiểm tra `frontend/.env` hoặc `frontend/.env.example` — đảm bảo `VITE_API_BASE_URL` được document rõ
- Kiểm tra `backend/app/main.py` CORS origins — thêm comment về cách thêm domain mới

**R3b. PWA Manifest & SEO**

Kiểm tra `frontend/public/manifest.webmanifest` hoặc cấu hình PWA trong `vite.config.ts`:
- `name`, `short_name`, `description` đúng tiếng Việt
- `start_url` và `scope` có comment hướng dẫn thay đổi khi có domain mới
- `theme_color`, `background_color` khớp với design system

Kiểm tra `frontend/index.html`:
- `<title>` đúng: "Nhật Ký Của Tôi – New Beginning"
- `<meta name="description">` có nội dung SEO phù hợp tiếng Việt (160 ký tự)
- `<meta property="og:title">`, `og:description`, `og:image` tồn tại và đúng
- `<link rel="canonical">` nếu chưa có, thêm với placeholder domain
- `<meta name="robots" content="index, follow">`

**R3c. Build & Performance**

- Chạy `npm run build` trong `frontend/` — phải exit code 0, không TypeScript error
- CSS bundle không tăng quá 10% so với baseline (hiện ~140KB gzipped ~24KB)

---

## Acceptance Criteria

### Landing Page & UI (R1)
- [ ] `BrandQRCode` component không còn tồn tại trong codebase; không còn `<BrandQRCode />` nào
- [ ] Section `app-download-grid` hiển thị cân đối sau khi xóa QR code
- [ ] PWA install button: khi `deferredPrompt` là null, không throw unhandled error — scroll xuống hướng dẫn hoặc hiện feedback message
- [ ] Tất cả 3 concept tabs chuyển đổi không gây JS error
- [ ] Nút "Đăng ký / Bắt đầu" → `/register`, form hiển thị đúng
- [ ] Không có horizontal scroll trên viewport 375px ở bất kỳ route nào
- [ ] Topbar `nav-island-center` hiển thị đúng giữa trên ≥991px

### Tính năng Core (R2)
- [ ] Memories: Create → hiển thị trong list → Edit → Delete cycle không lỗi
- [ ] Reflections: Tạo bài với 4 trường → submit → hiển thị đúng
- [ ] Goals: Status transition planned → in_progress → completed hoạt động
- [ ] Friends: Gửi lời mời → tab "Đã gửi" cập nhật; "Xem trang cá nhân" → `/profile/:id`
- [ ] Messages: Gửi tin nhắn → hiển thị trong conversation; unread count cập nhật
- [ ] Profile: Cập nhật display_name → user-pill trong topbar cập nhật ngay
- [ ] AI Agent: Mở popup không lỗi

### Production Readiness (R3)
- [ ] `npm run build` exit code 0, không TypeScript compile error
- [ ] Không còn hardcoded `nhat-ky-alpha.vercel.app` trong source (ngoài comment)
- [ ] `index.html` có đủ: title, meta description (≥50 chars), og:title, og:description
- [ ] PWA manifest có `name`, `short_name`, `start_url`, `theme_color`
- [ ] File báo cáo `CHANGES.md` được tạo tại root workspace với danh sách tất cả thay đổi đã thực hiện

### Báo cáo cuối
- [ ] File `CHANGES.md` tại `e:\new_beginning_fullstack\new_beginning_fullstack\CHANGES.md` tóm tắt: (1) lỗi tìm thấy và đã sửa, (2) tính năng đã kiểm tra ổn, (3) tính năng cần lưu ý thêm, (4) checklist chuẩn bị domain .com
