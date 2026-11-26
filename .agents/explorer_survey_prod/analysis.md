# Báo Cáo Phân Tích Kỹ Thuật: Production Readiness, Build, PWA & SEO (R3)

**Dự án**: Nhật Ký Của Tôi – New Beginning (PWA)  
**Thời gian thực hiện**: 2026-11-26  
**Chuyên môn**: Production Config & Infrastructure Analysis  
**Thư mục làm việc**: `.agents/explorer_survey_prod/`  
**Mục tiêu**: Rà soát toàn diện mức độ sẵn sàng production theo hạng mục R3 (R3a, R3b, R3c), phát hiện lỗ hổng cấu hình, biến môi trường, hardcoded domains, PWA manifest, SEO tags, baseline hiệu năng và lập checklist di chuyển sang tên miền `.com` chính thức.

---

## 1. Tóm Tắt Phát Hiện Cốt Lõi (Executive Summary)

1. **Hardcoded URLs & Biến Môi Trường (R3a)**:
   - Chuỗi `nhat-ky-alpha.vercel.app` **không bị hardcode** trực tiếp trong mã nguồn logic của frontend components (`src/api.ts` dùng `import.meta.env.VITE_API_BASE_URL`).
   - **Thiếu sót nghiêm trọng**: Cả hai file `frontend/.env` và `frontend/.env.example` **hoàn toàn chưa tồn tại**. Biến `VITE_API_BASE_URL` và `VITE_APP_URL` chưa được tài liệu hóa hay khai báo type trong `frontend/src/vite-env.d.ts`.
   - **Lỗi CORS tại Backend (`backend/app/main.py`)**: `CORSMiddleware` đang hardcode danh sách origin (`localhost`, `127.0.0.1`, `*.vercel.app`) và **hoàn toàn không dùng `settings.allowed_origins`** từ file `backend/.env`. Khi trỏ tên miền `.com` vào frontend, tất cả request API từ trình duyệt sẽ **bị CORS chặn 100%**.

2. **PWA Manifest & SEO (`vite.config.ts`, `index.html`) (R3b)**:
   - `frontend/index.html` đang để `<title>Nhật Ký — Sổ tay cá nhân</title>` (sai so với tên thương hiệu chuẩn "Nhật Ký Của Tôi – New Beginning").
   - `frontend/index.html` **thiếu toàn bộ** thẻ Open Graph (`og:title`, `og:description`, `og:image`, `og:type`, `og:locale`), thiếu thẻ `<link rel="canonical">`, thiếu `<meta name="robots">` và thẻ Twitter Card.
   - Thẻ `<meta name="description">` hiện tại chỉ dài 58 ký tự (chưa tối ưu chuẩn SEO 150–160 ký tự tiếng Việt).
   - `manifest` trong `vite.config.ts` đang đặt tên `Nhật Ký - New Beginning` (chưa đúng `Nhật Ký Của Tôi – New Beginning`), thiếu thuộc tính `lang: "vi"` (dẫn đến file build `dist/manifest.webmanifest` sinh ra `"lang": "en"`), thiếu comment hướng dẫn điều chỉnh `start_url` và `scope` khi đổi domain.

3. **Build & Baseline Hiệu Năng (R3c)**:
   - Kiểm tra `frontend/dist/assets/`:
     * CSS bundle hiện tại: `index-CUIpzhc-.css` = **140,041 bytes (~136.76 KB)**. Mức trần cho phép tăng không quá 10% là **154,045 bytes (~150.43 KB)**.
     * JS bundle hiện tại: `index-CB9bR8hF.js` = **402,571 bytes (~393.13 KB)**.
   - Cấu hình esbuild trong `vite.config.ts` đã bật drop `console` và `debugger` trong môi trường production.
   - `frontend/package.json` và `tsconfig.json` tuân thủ strict mode và bundler module resolution.

---

## 2. Chi Tiết Rà Soát Biến Môi Trường & Hardcoded URLs (R3a)

### 2.1. Tìm kiếm chuỗi `nhat-ky-alpha.vercel.app`
- **Phạm vi rà soát**: Toàn bộ codebase (thư mục `frontend/`, `backend/`, `docs/`, `docker-compose.yml`, `start.bat`, `package.json`).
- **Kết quả**:
  * Không có lời gọi API hoặc link trực tiếp nào trỏ cứng tới `nhat-ky-alpha.vercel.app` trong logic code React (`src/api.ts`, `src/App.tsx`, `src/components/*.tsx`).
  * Chuỗi staging domain này chỉ xuất hiện trong tài liệu yêu cầu gốc `ORIGINAL_REQUEST.md`.
  * Tại `backend/app/main.py` dòng 75: Cấu hình regex CORS `allow_origin_regex=r"https://.*\.vercel\.app|https://.*vercel\.app|http://(localhost|127\.0\.0\.1)(:\d+)?"` gián tiếp cho phép staging Vercel, nhưng sẽ loại trừ bất kỳ tên miền `.com` nào.

### 2.2. Hiện trạng các file Environment của Frontend
- **Đường dẫn**: `frontend/`
- **Quan sát thực tế**:
  * Không có file `frontend/.env`.
  * Không có file `frontend/.env.example`.
  * `frontend/.gitignore` (dòng 6 và 14) đã cấu hình ignore `.env` và `.env.local`.
- **Rà soát code `frontend/src/api.ts`**:
  * Dòng 1: `const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1'`
  * Ứng dụng phụ thuộc vào `VITE_API_BASE_URL` nhưng người phát triển hoặc devops deploy production sẽ không biết cấu hình biến này nếu không đọc code `api.ts`.
  * Chưa có biến `VITE_APP_URL` để phục vụ canonical link, share link trên mạng xã hội hoặc thông báo.
- **Rà soát TypeScript Env Definitions (`frontend/src/vite-env.d.ts`)**:
  * File hiện chỉ có:
    ```typescript
    /// <reference types="vite/client" />
    ```
  * Thiếu `interface ImportMetaEnv` định nghĩa kiểu dữ liệu cho `VITE_API_BASE_URL` và `VITE_APP_URL`, dễ gây cảnh báo TypeScript linter hoặc thiếu autocomplete.

### 2.3. Rà soát CORS & Cấu hình Domain tại Backend
- **Đường dẫn**: `backend/app/main.py` (dòng 61–79) và `backend/app/core/config.py` (dòng 1–16)
- **Đoạn mã hiện tại trong `backend/app/core/config.py`**:
  ```python
  class Settings(BaseSettings):
      database_url: str = "sqlite:///./new_beginning.db"
      jwt_secret_key: str = "replace-this-with-a-long-random-secret"
      jwt_expire_minutes: int = 60
      cors_origins: str = "http://localhost:5173"

      model_config = SettingsConfigDict(env_file=".env", extra="ignore")

      @property
      def allowed_origins(self) -> list[str]:
          return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]
  ```
- **Đoạn mã hiện tại trong `backend/app/main.py`**:
  ```python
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
- **Lỗ hổng & Nguy cơ**:
  1. `settings.allowed_origins` được sinh ra trong `config.py` từ biến môi trường `CORS_ORIGINS` nhưng **bị bỏ quên hoàn toàn**, không được truyền vào `allow_origins`.
  2. Mảng `allow_origins` bị cố định với localhost và `https://vercel.app`.
  3. Khi frontend deploy lên domain riêng (ví dụ `https://nhatkycuatoi.com`), trình duyệt gửi `Origin: https://nhatkycuatoi.com`, backend FastAPI sẽ từ chối trả header `Access-Control-Allow-Origin`, làm hỏng toàn bộ các chức năng đăng nhập, đăng ký, lấy dữ liệu.
  4. Chưa có comment hướng dẫn thêm domain mới hoặc regex cho domain production.

---

## 3. Chi Tiết Rà Soát PWA Manifest & SEO (R3b)

### 3.1. Cấu hình PWA Manifest (`frontend/vite.config.ts`)
- **Vị trí**: `frontend/vite.config.ts` (dòng 18–48)
- **Đối chiếu với yêu cầu R3b**:

| Thuộc tính | Hiện trạng trong code | Đánh giá & Khuyến nghị |
|---|---|---|
| `name` | `'Nhật Ký - New Beginning'` | Cần đổi thành `'Nhật Ký Của Tôi – New Beginning'` đúng chuẩn thương hiệu |
| `short_name` | `'Nhật Ký'` | Đạt chuẩn (dưới 12 ký tự, hiển thị trọn vẹn dưới icon màn hình điện thoại) |
| `description` | `'Không gian lưu giữ những câu chuyện và ký ức của bạn.'` (58 ký tự) | Nên nâng cấp thành câu mô tả biểu cảm hơn cho Gen Z |
| `lang` | Không khai báo | **Lỗi**: Khi build ra `dist/manifest.webmanifest`, giá trị mặc định là `"lang": "en"`. Cần bổ sung `lang: 'vi'` |
| `start_url` | `'/'` | Cần bổ sung comment giải thích cách điều chỉnh nếu triển khai dưới subpath |
| `scope` | `'/'` | Cần bổ sung comment giải thích phạm vi PWA |
| `theme_color` | `'#f5efe6'` | Khớp với `--bg-page: #f5efe6` và background design system |
| `background_color`| `'#f5efe6'` | Khớp với theme palette Butter |
| `display` | `'standalone'` | Đạt chuẩn PWA native feel |
| `orientation` | `'portrait'` | Đạt chuẩn hiển thị dọc điện thoại |
| `icons` | 192x192 (any), 512x512 (any), 512x512 (maskable) | Đạt chuẩn Android PWA, các file icon đều tồn tại trong `frontend/public/` |

### 3.2. Rà soát Thẻ SEO và Meta Tags (`frontend/index.html`)
- **Vị trí**: `frontend/index.html` (dòng 1–48)
- **Hiện trạng chi tiết**:
  ```html
  <meta name="theme-color" content="#f5efe6" />
  <meta name="description" content="Giữ điều đẹp đẽ. Học từ quá khứ. Cùng xây dựng ngày mai." />
  <title>Nhật Ký — Sổ tay cá nhân</title>
  ```
- **So sánh với Acceptance Criteria**:

| Hạng mục SEO | Trạng thái hiện tại | Yêu cầu chuẩn Production |
|---|---|---|
| `<title>` | `Nhật Ký — Sổ tay cá nhân` | **Không đạt**. Phải là `Nhật Ký Của Tôi – New Beginning` |
| `<meta name="description">` | 58 ký tự: `"Giữ điều đẹp đẽ. Học từ quá khứ. Cùng xây dựng ngày mai."` | Cần tối ưu tiếng Việt chuẩn SEO từ 150–160 ký tự |
| `<meta property="og:title">` | **Chưa có** | Cần thêm: `Nhật Ký Của Tôi – New Beginning` |
| `<meta property="og:description">` | **Chưa có** | Cần thêm mô tả tóm tắt tính năng (nhật ký, locket, góc nhìn lại) |
| `<meta property="og:image">` | **Chưa có** | Cần thêm ảnh preview khi chia sẻ Facebook/Zalo (trỏ `/pwa-512x512.png` hoặc `/logo.png`) |
| `<meta property="og:type">` | **Chưa có** | Cần thêm: `website` |
| `<meta property="og:locale">` | **Chưa có** | Cần thêm: `vi_VN` |
| `<link rel="canonical">` | **Chưa có** | Cần thêm thẻ canonical với placeholder domain `.com` |
| `<meta name="robots">` | **Chưa có** | Cần thêm: `<meta name="robots" content="index, follow" />` |
| Twitter Card | **Chưa có** | Cần thêm `twitter:card`, `twitter:title`, `twitter:description`, `twitter:image` |

---

## 4. Chi Tiết Rà Soát Build & Hiệu Năng (R3c)

### 4.1. Phân tích `package.json` và `tsconfig.json`
- **Frontend Dependencies**:
  * `@vercel/analytics`: `^2.0.1` (sẵn sàng theo dõi traffic)
  * `lucide-react`: `^0.468.0` (icon tree-shaken tốt)
  * `react` / `react-dom`: `^18.3.1`
  * `react-router-dom`: `^6.28.0`
- **Frontend DevDependencies**:
  * `typescript`: `~5.6.3`
  * `vite`: `^6.0.1`
  * `vite-plugin-pwa`: `^2.0.0`
  * `@vitejs/plugin-react`: `^4.3.4`
- **Root `package.json`**:
  * Có devDependency `"typescript": "^6.0.3"` (phiên bản bất thường do TS 6.0 chưa phát hành), tuy nhiên frontend build độc lập trong thư mục `frontend/` nên không bị ảnh hưởng trực tiếp.
- **Kiểm tra `frontend/tsconfig.json`**:
  * Tuân thủ `noEmit: true`, `strict: true`, `noUnusedLocals: true`, `noUnusedParameters: true`.
  * Có `tsconfig.tsbuildinfo` chứng minh dự án đã từng compile sạch không lỗi cú pháp.

### 4.2. Baseline Kích Thước Bundle
Từ thư mục build thực tế `frontend/dist/assets/`:
- **CSS Bundle**: `index-CUIpzhc-.css`
  * Dung lượng uncompressed: **140,041 bytes (~136.76 KB)**
  * Dung lượng gzipped ước tính: **~24 KB**
  * Ngưỡng tăng tối đa cho phép (+10% baseline theo Acceptance Criteria):
    $$\text{Max CSS Bundle} = 140,041 \times 1.10 = 154,045\text{ bytes} \approx 150.43\text{ KB}$$
  * Đánh giá: CSS hiện tại nằm trọn trong 1 file bundle; khi thực hiện các chỉnh sửa UI/UX (R1), cần lưu ý không import thêm thư viện CSS nặng để tránh vượt ngưỡng 154 KB này.
- **JS Bundle**: `index-CB9bR8hF.js`
  * Dung lượng: **402,571 bytes (~393.13 KB)**.
  * Đã được Vite minify và esbuild drop console/debugger khi build PROD.

### 4.3. Kiểm tra Service Worker & Caching Strategy
- Trong `vite.config.ts`:
  * `registerType: 'autoUpdate'`: Tự động kích hoạt SW mới khi có bản cập nhật.
  * `workbox.navigateFallback: 'index.html'`: Hỗ trợ SPA routing offline.
  * `globPatterns: ['**/*.{js,css,html,ico,png,svg,woff2}']`: Đảm bảo toàn bộ asset tĩnh và font chữ Inter/Playfair được precache mượt mà.

---

## 5. Đề Xuất Mã Nguồn Cụ Thể (Proposed Changes)

### 5.1. Tạo mới `frontend/.env.example`
File này giúp lập trình viên và môi trường CI/CD biết chính xác biến cần cung cấp:
```env
# URL API Backend FastAPI (Ví dụ: http://localhost:8000/api/v1 hoặc https://api.nhatkycuatoi.com/api/v1)
VITE_API_BASE_URL=http://localhost:8000/api/v1

# Tên miền chính thức của ứng dụng Frontend (Ví dụ: https://nhatkycuatoi.com)
VITE_APP_URL=http://localhost:5173
```

### 5.2. Cập nhật `frontend/src/vite-env.d.ts`
Bổ sung khai báo TypeScript cho biến môi trường:
```typescript
/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_API_BASE_URL?: string
  readonly VITE_APP_URL?: string
}

interface ImportMeta {
  readonly env: ImportMetaEnv
}
```

### 5.3. Sửa `backend/app/main.py` để kết hợp `settings.allowed_origins`
Thay thế đoạn cấu hình CORS hiện tại bằng mã nguồn linh hoạt:
```python
# Cấu hình CORS toàn diện: kết hợp CORS_ORIGINS từ .env/settings cùng các origin local và staging
custom_origins = settings.allowed_origins
default_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:5174",
    "http://127.0.0.1:5174",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:4173",
    "http://127.0.0.1:4173",
    "https://vercel.app",
]
# Hợp nhất và loại bỏ trùng lặp
all_allowed_origins = list(dict.fromkeys(default_origins + custom_origins))

app.add_middleware(
    CORSMiddleware,
    allow_origins=all_allowed_origins,
    # Hỗ trợ staging Vercel, localhost với mọi port, hoặc thêm domain .com của dự án
    allow_origin_regex=r"https://.*\.vercel\.app|https://.*vercel\.app|http://(localhost|127\.0\.0\.1)(:\d+)?|https://(www\.)?.*\.com",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### 5.4. Cập nhật `frontend/vite.config.ts` (PWA Manifest)
```typescript
      manifest: {
        name: 'Nhật Ký Của Tôi – New Beginning',
        short_name: 'Nhật Ký',
        description: 'Nền tảng lưu giữ ký ức, góc nhìn lại cảm xúc và kết nối bạn bè qua Locket dành cho Gen Z.',
        theme_color: '#f5efe6',
        background_color: '#f5efe6',
        display: 'standalone',
        orientation: 'portrait',
        lang: 'vi',
        // start_url và scope: Mặc định '/' cho root domain. Nếu deploy dưới sub-path (ví dụ /app/), cần chỉnh thành sub-path tương ứng.
        start_url: '/',
        scope: '/',
        icons: [
          {
            src: '/pwa-192x192.png',
            sizes: '192x192',
            type: 'image/png',
            purpose: 'any'
          },
          {
            src: '/pwa-512x512.png',
            sizes: '512x512',
            type: 'image/png',
            purpose: 'any'
          },
          {
            src: '/pwa-512x512.png',
            sizes: '512x512',
            type: 'image/png',
            purpose: 'maskable'
          }
        ]
      },
```

### 5.5. Cập nhật `frontend/index.html` (SEO, Canonical & OpenGraph)
```html
<!doctype html>
<html lang="vi">
  <head>
    <meta charset="UTF-8" />
    <meta
      name="viewport"
      content="width=device-width, initial-scale=1.0, viewport-fit=cover"
    />
    <meta name="theme-color" content="#f5efe6" />

    <title>Nhật Ký Của Tôi – New Beginning</title>

    <!-- SEO Meta Tags -->
    <meta
      name="description"
      content="Nhật Ký Của Tôi – New Beginning: Nền tảng nhật ký cảm xúc, lưu giữ ký ức thanh xuân, nhìn lại bài học và kết nối bạn bè chân thành qua Locket dành cho Gen Z."
    />
    <meta name="robots" content="index, follow" />
    <!-- TODO: update to production domain when custom .com domain is active -->
    <link rel="canonical" href="https://nhat-ky-alpha.vercel.app/" />

    <!-- Open Graph / Facebook / Zalo -->
    <meta property="og:type" content="website" />
    <meta property="og:locale" content="vi_VN" />
    <meta property="og:title" content="Nhật Ký Của Tôi – New Beginning" />
    <meta
      property="og:description"
      content="Nền tảng lưu giữ ký ức, góc nhìn lại cảm xúc và kết nối bạn bè qua Locket dành cho Gen Z."
    />
    <meta property="og:image" content="/pwa-512x512.png" />
    <meta property="og:url" content="https://nhat-ky-alpha.vercel.app/" />

    <!-- Twitter Card -->
    <meta name="twitter:card" content="summary_large_image" />
    <meta name="twitter:title" content="Nhật Ký Của Tôi – New Beginning" />
    <meta
      name="twitter:description"
      content="Nền tảng lưu giữ ký ức, góc nhìn lại cảm xúc và kết nối bạn bè qua Locket dành cho Gen Z."
    />
    <meta name="twitter:image" content="/pwa-512x512.png" />

    <!-- PWA & Mobile Web App -->
    <meta name="application-name" content="Nhật Ký Của Tôi" />
    <meta name="mobile-web-app-capable" content="yes" />

    <!-- iOS Meta Tags -->
    <meta name="apple-mobile-web-app-capable" content="yes" />
    <meta name="apple-mobile-web-app-title" content="Nhật Ký" />
    <meta name="apple-mobile-web-app-status-bar-style" content="default" />

    <!-- Favicon & App Icons -->
    <link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png" />
    <link rel="icon" type="image/png" sizes="16x16" href="/favicon-16x16.png" />
    <link rel="icon" type="image/png" sizes="192x192" href="/pwa-192x192.png" />
    <link rel="icon" type="image/png" sizes="512x512" href="/pwa-512x512.png" />
    <link rel="shortcut icon" href="/favicon.png" />
    <link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png" />
    <link rel="apple-touch-icon-precomposed" href="/apple-touch-icon-precomposed.png" />
  </head>

  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
```

---

## 6. Checklist Chuẩn Bị Triển Khai Tên Miền `.com` (Domain Migration Checklist)

Khi hệ thống sẵn sàng bàn giao và khách hàng cấu hình tên miền `.com` (ví dụ: `nhatkycuatoi.com`), thực hiện tuần tự danh sách kiểm tra sau:

- [ ] **1. Đăng ký & Trỏ DNS Tên Miền**:
  * Tạo bản ghi CNAME hoặc A record trỏ `nhatkycuatoi.com` và `www.nhatkycuatoi.com` về máy chủ hosting frontend (Vercel / Nginx / Cloudflare Pages).
  * Tạo subdomain API (ví dụ `api.nhatkycuatoi.com`) trỏ về máy chủ FastAPI backend.
  * Kích hoạt chứng chỉ SSL/TLS (HTTPS) tự động qua Let's Encrypt hoặc Cloudflare.

- [ ] **2. Cập nhật Biến Môi Trường Frontend**:
  * Tạo file `frontend/.env.production` (hoặc cấu hình Environment Variables trên dashboard Vercel):
    - `VITE_API_BASE_URL=https://api.nhatkycuatoi.com/api/v1`
    - `VITE_APP_URL=https://nhatkycuatoi.com`
  * Chạy `npm run build` để đóng gói lại frontend với URL production mới.

- [ ] **3. Cập nhật Biến Môi Trường & CORS Backend**:
  * Trong file `backend/.env` trên server:
    - Đặt `CORS_ORIGINS=https://nhatkycuatoi.com,https://www.nhatkycuatoi.com`
    - Đặt `DATABASE_URL` sang PostgreSQL hoặc backup SQLite an toàn.
    - Đặt `JWT_SECRET_KEY` bằng một chuỗi ngẫu nhiên bảo mật cao (ít nhất 32 ký tự).
  * Restart tiến trình backend FastAPI (`uvicorn app.main:app`).

- [ ] **4. Cập nhật SEO Canonical & OpenGraph trong `frontend/index.html`**:
  * Sửa `<link rel="canonical" href="https://nhatkycuatoi.com/" />`
  * Sửa `<meta property="og:url" content="https://nhatkycuatoi.com/" />`
  * Kiểm tra hiển thị qua Facebook Sharing Debugger và Zalo Developer Debugger.

- [ ] **5. Xử lý Service Worker & Cache PWA Khi Đổi Tên Miền**:
  * Khi người dùng truy cập tên miền mới `.com`, Service Worker sẽ tự động đăng ký mới dưới origin mới.
  * Khuyến cáo thêm script kiểm tra nếu phát hiện người dùng vào domain cũ `nhat-ky-alpha.vercel.app` thì redirect 301 về domain mới `https://nhatkycuatoi.com$request_uri`.

- [ ] **6. Kiểm thử Toàn Diện trên Tên Miền Thật**:
  * Kiểm tra luồng PWA Install prompt trên Android Chrome và iOS Safari.
  * Kiểm tra gửi nhận tin nhắn và chuông thông báo Web Audio API qua HTTPS.
  * Kiểm tra tải ảnh Locket và nén canvas dưới kết nối 4G/5G.
