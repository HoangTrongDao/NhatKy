# Project: Nhật Ký Của Tôi – New Beginning (Production Overhaul)

## Architecture
- **Frontend**: React 18 + TypeScript + Vite PWA. Single-page application with hash/browser routing, modular page components in `frontend/src/components/`, central styling in `frontend/src/styles.css`, API client in `frontend/src/api.ts`.
- **Backend**: FastAPI + SQLAlchemy + SQLite (`backend/new_beginning.db`). RESTful API endpoints at `backend/app/api/v1/`, settings and CORS configuration in `backend/app/core/config.py` and `backend/app/main.py`.
- **State & Data Flow**: User authentication state managed in `App.tsx` and persisted in `localStorage`. Cross-component messaging uses custom window events (`nb_messages_updated`, `open-ai-agent`).
- **Target Deployment**: Production with custom .com domain, PWA capabilities, responsive layout (mobile 375px to desktop >=991px).

---

## Feature Inventory

Every requirement and survey finding is inventoried below with assigned milestone:

| # | Feature / Item | Description | Milestone | Source |
|---|----------------|-------------|-----------|--------|
| 1 | Remove BrandQRCode | Delete non-functional SVG `BrandQRCode` component and its usage in `HomePage.tsx` | M1 | R1a / Survey UI |
| 2 | PWA Benefit Showcase Card | Add `PWABenefitsShowcase` card in `HomePage.tsx` to balance `.app-download-grid` | M1 | R1a / Survey UI |
| 3 | Install Button Fallback | Handle `deferredPrompt == null` gracefully (scroll to instructions / feedback) | M1 | R1a / Survey UI |
| 4 | Landing Page 3 Concepts | Verify seamless switching of Concept 1, 2, 3 without JS errors | M1 | R1b / Survey UI |
| 5 | Register CTA Buttons | Add prominent "Đăng ký / Bắt đầu ngay" CTA buttons linking to `/register` in Landing hero and Topbar | M1 | R1b / Survey UI |
| 6 | Topbar `nav-island-center` | Verify desktop >=991px centering, tablet/mobile drawer toggle and 0-gap alignment | M1 | R1c / Survey UI |
| 7 | 375px Responsive Fixes | Eliminate horizontal scroll on 375px viewport (platform tabs overflow, profile stats grid) | M1 | R1c / Survey UI |
| 8 | CSS Defect Remediation | Fix mobile drawer 8px gap (`top: 70px`), undefined `--nature-*-soft` variables, duplicate hover blocks | M1 | R1c / Survey UI |
| 9 | Connect AI Agent Listener | Register `window.addEventListener('open-ai-agent')` in `AIAgentAssistant.tsx` | M1 | R1b / Survey UI & Features |
| 10 | Auth Flow & Redirect | Fix `AuthPage.tsx` redirect to `/` upon login; improve Pydantic 422 error formatting in `api.ts`; fix typo in `ForgotPassword.tsx` | M2 | R2 / Survey Features |
| 11 | Memories Image Input & Debounce | Add `image_url` input/support in Create & Edit forms; fix search debounce race condition in `MemoriesPage.tsx` | M2 | R2 / Survey Features |
| 12 | Reflections Esc Close | Add `Escape` key close listener for lightbox in `ReflectionsPage.tsx` | M2 | R2 / Survey Features |
| 13 | Goals Status Filter & 3-State Workflow | Add `status` filter parameter in backend `goals.py` and filter tabs in `GoalsPage.tsx`; allow resetting to `planned` | M2 | R2 / Survey Features |
| 14 | Locket Caption Input | Add missing caption input field in Locket publish box in `LocketPage.tsx` | M2 | R2 / Survey Features |
| 15 | Friends Route Protection & Actions | Protect `/friends` with `<RequireUser>` in `App.tsx`; ensure tab updates; verify `/profile/:id` links | M2 | R2 / Survey Features |
| 16 | Messages Navigation & Instant Badge | Fix profile navigation query param (`?user=`), dispatch `nb_messages_updated` event on message send/read | M2 | R2 / Survey Features |
| 17 | Community Feed & Lightbox | Verify public memories feed display and author names in `CommunityPage.tsx` | M2 | R2 / Survey Features |
| 18 | Profile & Topbar Realtime Update | Verify user edit updates topbar user-pill; fix navigation link to messages | M2 | R2 / Survey Features |
| 19 | Dashboard Stats Integration | Verify stats display (`total memories, reflections, goals, days joined`) | M2 | R2 / Survey Features |
| 20 | Environment Variables & Docs | Create `frontend/.env.example` and `frontend/.env`, type definitions in `vite-env.d.ts` | M3 | R3a / Survey Prod |
| 21 | Backend CORS Domain Configuration | Update `backend/app/main.py` to incorporate `settings.allowed_origins` and custom .com regex | M3 | R3a / Survey Prod |
| 22 | PWA Manifest Update | Set `name` to "Nhật Ký Của Tôi – New Beginning", add `lang: 'vi'`, comments for `start_url` and `scope` | M3 | R3b / Survey Prod |
| 23 | SEO Tags in `index.html` | Update `<title>`, 150-char `<meta name="description">`, Open Graph tags, canonical link, robots meta | M3 | R3b / Survey Prod |
| 24 | Build & CSS Bundle Verification | Run `npm run build` in `frontend/`, verify 0 TypeScript errors, CSS bundle <= 154,045 bytes | M4 | R3c / Survey Prod |
| 25 | Comprehensive CHANGES.md | Generate comprehensive report covering bugs fixed, verified features, production notes, .com migration checklist | M4 | AC / User Request |
| 26 | Dual-Track E2E Test Suite | Automated testing covering Tiers 1-4 for all features across UI, Auth, CRUD, and production readiness | Test Track | Dual Track |

---

## Milestones

| # | Name | Scope | Dependencies | Status |
|---|------|-------|-------------|--------|
| M1 | UI/UX & Responsive Overhaul | Items 1–9: BrandQRCode removal, PWA benefit card, register CTAs, Topbar, 375px responsive, styles.css, AI popup trigger | none | IN_PROGRESS (worker: c6e643bc) |
| M2 | Core Feature Flows Remediation | Items 10–19: Auth redirect & 422 errors, Memories image & debounce, Goals status filter & workflow, Locket caption, Friends & Messages route & event fixes | M1 | PLANNED |
| M3 | Production Readiness & PWA/SEO | Items 20–23: Frontend env files, TypeScript env types, Backend CORS origins, PWA manifest, SEO meta tags in index.html | none (parallel with M1/M2) | PLANNED |
| M4 | Final Build, Verification & Documentation | Items 24–25: `npm run build` verification, bundle size check, comprehensive `CHANGES.md` report | M1, M2, M3 | PLANNED |
| ET | E2E Testing Track | Item 26: Requirement-driven E2E test suite (Tiers 1-4) & publication of `TEST_READY.md` | none | IN_PROGRESS (writer: d0508db0) |

---

## Code Layout & Ownership Boundaries

- **Milestone M1**:
  - `frontend/src/components/HomePage.tsx`
  - `frontend/src/components/Layout.tsx`
  - `frontend/src/components/AIAgentAssistant.tsx`
  - `frontend/src/styles.css`
- **Milestone M2**:
  - `frontend/src/components/AuthPage.tsx`
  - `frontend/src/components/ForgotPassword.tsx`
  - `frontend/src/components/MemoriesPage.tsx`
  - `frontend/src/components/ReflectionsPage.tsx`
  - `frontend/src/components/GoalsPage.tsx`
  - `backend/app/api/v1/goals.py`
  - `frontend/src/components/LocketPage.tsx`
  - `frontend/src/components/FriendsPage.tsx`
  - `frontend/src/components/MessagesPage.tsx`
  - `frontend/src/components/ProfilePage.tsx`
  - `frontend/src/App.tsx`
  - `frontend/src/api.ts`
- **Milestone M3**:
  - `frontend/.env.example`
  - `frontend/.env`
  - `frontend/src/vite-env.d.ts`
  - `backend/app/main.py`
  - `frontend/vite.config.ts`
  - `frontend/index.html`
- **Milestone M4**:
  - `e:\new_beginning_fullstack\new_beginning_fullstack\CHANGES.md`
- **Test Track**:
  - `e:\new_beginning_fullstack\new_beginning_fullstack\TEST_INFRA.md`
  - `e:\new_beginning_fullstack\new_beginning_fullstack\TEST_READY.md`
  - `tests/e2e/` or test scripts

---

## Interface Contracts

### AI Agent Trigger Contract
- Dispatch: `window.dispatchEvent(new CustomEvent('open-ai-agent'))`
- Listener in `AIAgentAssistant.tsx`: `window.addEventListener('open-ai-agent', () => setIsOpen(true))`

### Messages Navigation Contract
- Link: `/messages?user=<userId>`
- Reader in `MessagesPage.tsx`: Reads both `searchParams.get('user')` and fallback `searchParams.get('userId')`.
- Realtime Event: `window.dispatchEvent(new Event('nb_messages_updated'))` upon sending/receiving/marking messages read.

### Goals Filter Contract
- Backend: `GET /api/v1/goals?status=planned|in_progress|completed&limit=20&offset=0`
- Query param: `status: str | None = Query(default=None)`
- Frontend: State tabs `all`, `planned`, `in_progress`, `completed`.
