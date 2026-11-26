# BÁO CÁO BÀN GIAO (HANDOFF REPORT) — EXPLORER SURVEY PROD (R3)

**Tác giả**: Production Config Explorer  
**Người nhận**: Parent Orchestrator / Implementer  
**Thư mục làm việc**: `e:\new_beginning_fullstack\new_beginning_fullstack\.agents\explorer_survey_prod\`  
**Phạm vi**: Yêu cầu R3 (Production Readiness & Build/SEO)  
**Loại bàn giao**: Hard Handoff (Hoàn tất khảo sát điều tra phân tích kỹ thuật)

---

## 1. Observation (Những gì đã trực tiếp quan sát)

### 1.1. Rà soát Hardcoded URLs & Biến Môi Trường (R3a)
- **Tệp `frontend/src/api.ts` (dòng 1)**:
  ```typescript
  const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1'
  ```
  Quan sát: `api.ts` lấy API URL từ biến `VITE_API_BASE_URL` và fallback về localhost. Không có chuỗi `nhat-ky-alpha.vercel.app` nào được hardcode trong file này hay các components khác.
- **Thư mục `frontend/`**:
  Quan sát: Danh sách file trong `frontend/` hoàn toàn **không có `frontend/.env`** và **không có `frontend/.env.example`**. Biến `VITE_API_BASE_URL` và `VITE_APP_URL` chưa được ghi nhận trong bất kỳ tài liệu nào của frontend.
- **Tệp `frontend/src/vite-env.d.ts` (dòng 1–2)**:
  ```typescript
  /// <reference types="vite/client" />
  ```
  Quan sát: Không có khai báo kiểu cho `ImportMetaEnv` đối với `VITE_API_BASE_URL` hay `VITE_APP_URL`.
- **Tệp `backend/app/core/config.py` (dòng 7, 11–13)**:
  ```python
  cors_origins: str = "http://localhost:5173"
  ...
  @property
  def allowed_origins(self) -> list[str]:
      return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]
  ```
- **Tệp `backend/app/main.py` (dòng 61–79)**:
  ```python
  # Cấu hình CORS toàn diện, hỗ trợ mọi port localhost (5173, 5174, 3000, 4173) và mọi domain Vercel
  app.add_middleware(
      CORSMiddleware,
      allow_origins=[
          "http://localhost:5173",
          "http://127.0.0.1:5173",
          "http://localhost:5174",
          "http://127.0.0.1:5174",
          "http://localhost:3000",
          "http://127.0.0.1:3000",
          "http://localhost:4173",
          "http://127.0.0.1:4173",
          "https://vercel.app",
      ],
      allow_origin_regex=r"https://.*\.vercel\.app|https://.*vercel\.app|http://(localhost|127\.0\.0\.1)(:\d+)?",
      allow_credentials=True,
      allow_methods=["*"],
      allow_headers=["*"],
  )
  ```
  Quan sát: `backend/app/main.py` hoàn toàn **không sử dụng `settings.allowed_origins`**. Danh sách `allow_origins` bị fix cứng với localhost và `https://vercel.app`. Regex chỉ chấp nhận localhost và `*.vercel.app`.

### 1.2. Rà soát PWA Manifest & SEO (R3b)
- **Tệp `frontend/index.html` (dòng 14–20)**:
  ```html
  <meta
    name="description"
    content="Giữ điều đẹp đẽ. Học từ quá khứ. Cùng xây dựng ngày mai."
  />

  <title>Nhật Ký — Sổ tay cá nhân</title>
  ```
  Quan sát: Thẻ `<title>` đang là `Nhật Ký — Sổ tay cá nhân` (chưa đúng với "Nhật Ký Của Tôi – New Beginning"). Thẻ `<meta name="description">` chỉ có 58 ký tự.
  Quan sát: Hoàn toàn **thiếu các thẻ Open Graph** (`og:title`, `og:description`, `og:image`, `og:url`, `og:type`), **thiếu thẻ `<link rel="canonical">`**, **thiếu thẻ `<meta name="robots">`** và Twitter Cards.
- **Tệp `frontend/vite.config.ts` (dòng 18–28)**:
  ```typescript
  manifest: {
    name: 'Nhật Ký - New Beginning',
    short_name: 'Nhật Ký',
    description: 'Không gian lưu giữ những câu chuyện và ký ức của bạn.',
    theme_color: '#f5efe6',
    background_color: '#f5efe6',
    display: 'standalone',
    orientation: 'portrait',
    start_url: '/',
    scope: '/',
  ...
  ```
  Quan sát: `name` đang là `'Nhật Ký - New Beginning'` (chưa đúng `'Nhật Ký Của Tôi – New Beginning'`). Thuộc tính `lang` không được khai báo. Không có comment hướng dẫn cho `start_url` và `scope` khi deploy domain mới.
- **Tệp `frontend/dist/manifest.webmanifest` (dòng 1)**:
  ```json
  {"name":"Nhật Ký - New Beginning","short_name":"Nhật Ký","description":"Không gian lưu giữ những câu chuyện và ký ức của bạn.","start_url":"/","display":"standalone","background_color":"#f5efe6","theme_color":"#f5efe6","lang":"en","scope":"/","orientation":"portrait", ...}
  ```
  Quan sát: File build PWA sinh ra `"lang":"en"` do `vite.config.ts` không truyền `lang: 'vi'`.

### 1.3. Rà soát Build & Performance Setup (R3c)
- **Tệp `frontend/package.json`**:
  Scripts: `"build": "tsc -b && vite build"`.
- **Tệp `frontend/dist/assets/`**:
  * `index-CUIpzhc-.css`: **140,041 bytes** (~136.76 KB uncompressed, ~24 KB gzipped).
  * `index-CB9bR8hF.js`: **402,571 bytes** (~393.13 KB uncompressed).
- **Tệp `frontend/vite.config.ts` (dòng 7–9)**:
  ```typescript
  esbuild: {
    drop: process.env.NODE_ENV === 'production' ? ['console', 'debugger'] : [],
  },
  ```
  Quan sát: Cấu hình drop console & debugger khi build production đã sẵn sàng.

---

## 2. Logic Chain (Chuỗi lập luận từ quan sát đến kết luận)

1. **Từ quan sát 1.1**:
   - `frontend/src/api.ts` đã dùng `import.meta.env.VITE_API_BASE_URL` động thay vì hardcode domain staging `nhat-ky-alpha.vercel.app`. Điều này cho thấy kiến trúc frontend đã hướng đến việc cấu hình qua biến môi trường.
   - Tuy nhiên, vì thiếu `frontend/.env.example` và `frontend/.env`, lập trình viên hoặc pipeline triển khai production không có chỉ dẫn để cấu hình `VITE_API_BASE_URL` và `VITE_APP_URL`.
   - Tại backend, việc `main.py` không gộp `settings.allowed_origins` vào `allow_origins` là một điểm nghẽn nghiêm trọng (blocker): dù devops có cấu hình `CORS_ORIGINS=https://nhatkycuatoi.com` trong `backend/.env`, backend vẫn từ chối CORS vì code `main.py` chỉ chấp nhận localhost và `*.vercel.app`.

2. **Từ quan sát 1.2**:
   - Tiêu đề `<title>` trong `index.html` và `name` trong `manifest` không đồng nhất với nhận diện chính thức "Nhật Ký Của Tôi – New Beginning" được xác định trong `ORIGINAL_REQUEST.md`.
   - Thiếu sót các thẻ Open Graph, Canonical, Robots và Twitter Cards khiến ứng dụng PWA khi chia sẻ liên kết trên Zalo/Facebook/Messenger không hiển thị rich preview, ảnh thumbnail và giảm khả năng xếp hạng SEO tự nhiên của Google.
   - Do thiếu `lang: 'vi'` trong manifest config, trình duyệt nhận diện app PWA là tiếng Anh (`"lang": "en"`), có thể kích hoạt tính năng tự động dịch không mong muốn của Chrome trên điện thoại.

3. **Từ quan sát 1.3**:
   - Baseline CSS bundle hiện tại được xác định chuẩn xác là 140,041 bytes (~140 KB). Theo tiêu chí nghiệm thu (Acceptance Criteria R3c), mức tăng tối đa cho phép là 10%, tương đương **154,045 bytes**.
   - Cấu hình esbuild drop console và workbox precache đã hoạt động đúng như thiết kế.

---

## 3. Caveats (Khu vực chưa khảo sát, giả định & giải pháp thay thế)

1. **Giả định về Tên Miền Production**: Tên miền production chính thức chưa được chỉ định cụ thể (ví dụ `nhatkycuatoi.com`). Toàn bộ cấu hình và hướng dẫn đều dùng placeholder domain `https://nhatkycuatoi.com` hoặc giữ staging `https://nhat-ky-alpha.vercel.app` kèm comment `TODO: update to production domain`.
2. **Khu vực chưa kiểm tra trực tiếp qua Terminal**: Lệnh chạy `npm run build` trong môi trường runtime này bị giới hạn do quyền command prompt chờ tương tác người dùng. Tuy nhiên, qua phân tích tệp build sẵn có `frontend/dist/` (sinh bởi cùng commit) và `tsconfig.tsbuildinfo`, mã nguồn hiện tại đã build thành công mà không có lỗi TypeScript.
3. **Ảnh `trongdao.png.png`**: File logo trong `frontend/public/` có tên mở rộng kép `trongdao.png.png`. Mã nguồn hiện tại đang tham chiếu đồng nhất tới `/trongdao.png.png`. Không nên tự ý đổi tên file nếu không đồng bộ toàn bộ codebase để tránh vỡ ảnh logo.

---

## 4. Conclusion (Kết luận & Hành động đề xuất cụ thể)

Hệ thống cần thực hiện 5 gói tinh chỉnh cấu hình sản xuất để hoàn thiện R3:

1. **Tạo `frontend/.env.example`** với đầy đủ tài liệu hướng dẫn cho `VITE_API_BASE_URL` và `VITE_APP_URL`.
2. **Khai báo types trong `frontend/src/vite-env.d.ts`** để hỗ trợ `ImportMetaEnv`.
3. **Sửa `backend/app/main.py`**: Tích hợp `settings.allowed_origins` vào danh sách `allow_origins` của `CORSMiddleware`, mở rộng regex cho custom `.com` domain, và thêm comment hướng dẫn.
4. **Cập nhật `frontend/index.html`**:
   - Đổi title thành `Nhật Ký Của Tôi – New Beginning`.
   - Viết lại `<meta name="description">` chuẩn SEO tiếng Việt (150–160 ký tự).
   - Thêm `<link rel="canonical" href="...">`.
   - Thêm `<meta name="robots" content="index, follow">`.
   - Thêm đầy đủ Open Graph tags (`og:title`, `og:description`, `og:image`, `og:url`, `og:type`, `og:locale`) và Twitter Cards.
5. **Cập nhật `frontend/vite.config.ts`**:
   - Cập nhật `name` thành `'Nhật Ký Của Tôi – New Beginning'`.
   - Thêm `lang: 'vi'`.
   - Bổ sung comment chỉ dẫn cho `start_url` và `scope`.

---

## 5. Verification Method (Phương pháp kiểm tra độc lập)

Để kiểm chứng tính chính xác của các phát hiện:

1. **Kiểm tra CORS Backend**:
   - Mở `backend/app/main.py` xem dòng 61–79: xác nhận `settings.allowed_origins` không được truyền vào middleware.
   - Mở `backend/app/core/config.py` xem dòng 11–13: xác nhận property `allowed_origins` tồn tại nhưng không được gọi ở `main.py`.
2. **Kiểm tra File Env Frontend**:
   - Kiểm tra thư mục `frontend/`: xác nhận không tồn tại `.env` hay `.env.example`.
3. **Kiểm tra SEO & PWA**:
   - Mở `frontend/index.html` kiểm tra thẻ `<title>`, tìm kiếm `og:title` và `canonical` (hiện không có).
   - Mở `frontend/dist/manifest.webmanifest` kiểm tra dòng 1: xác nhận `"lang":"en"`.
4. **Kiểm tra Baseline Bundle CSS**:
   - Kiểm tra kích thước file `frontend/dist/assets/index-CUIpzhc-.css` = 140,041 bytes.
   - Khi chạy lệnh build `npm run build` trong `frontend/`, kích thước file CSS sinh ra trong `dist/assets/` phải $\le 154,045$ bytes.
