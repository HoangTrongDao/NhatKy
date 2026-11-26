## 2026-11-26T06:17:37Z

You are Worker M1 for the production overhaul of 'Nhật Ký Của Tôi – New Beginning' PWA.
Your working directory is: e:\new_beginning_fullstack\new_beginning_fullstack\.agents\worker_m1\
Project Root: e:\new_beginning_fullstack\new_beginning_fullstack

Your exclusive write ownership covers ONLY these files:
- frontend/src/components/HomePage.tsx
- frontend/src/components/Layout.tsx
- frontend/src/components/AIAgentAssistant.tsx
- frontend/src/styles.css

Tasks for Milestone M1 (UI/UX & Responsive Overhaul):
1. Remove `BrandQRCode` component (lines ~194-287) and all its usages (`<BrandQRCode />` at line ~1074) in `HomePage.tsx`. Remove unused `QrCode` import.
2. Replace `BrandQRCode` in section "Tải Ứng Dụng Trong 3 Giây" with `PWABenefitsShowcase` card (displaying PWA visual benefits with icons: instant home screen open, offline security, save 99% storage, and clear callout to click the install button on the left). Rebalance `.app-download-grid` styling so both columns look balanced and aesthetically pleasing.
3. Update PWA install button and `deferredPrompt` handling: when `deferredPrompt` is null, do NOT throw an unhandled error; gracefully scroll down to the installation instructions / platform guide and show a friendly toast or feedback message.
4. Verify all 3 concept switcher layouts (Concept 1: Core, Concept 2: Locket, Concept 3: AI) switch smoothly with zero JS errors.
5. Add primary CTA buttons "Đăng ký / Bắt đầu ngay" linking to `/register` (with proper form presentation) across Concept 1, Concept 2, and Concept 3 hero sections in `HomePage.tsx`. Also add "Bắt đầu ngay" link to `/register` in `Layout.tsx` topbar guest actions and separate login/register links in the mobile drawer.
6. Connect AI Agent popup: in `frontend/src/components/AIAgentAssistant.tsx`, register a `window.addEventListener('open-ai-agent', () => setIsOpen(true))` listener so clicking "Trò chuyện cùng AI Agent" in Concept 3 or floating buttons opens the dialog reliably.
7. Fix 375px responsive overflow:
   - Add `overflow-x: auto; scrollbar-width: none;` to `.platform-tabs` in `styles.css`.
   - Ensure `.milestone-stats-row` wraps gracefully on <=480px (e.g. 2 columns).
   - Ensure no horizontal scrollbar on 375px viewport across all routes.
8. Clean up CSS defects in `frontend/src/styles.css`:
   - Fix mobile drawer top offset: change `.mobile-nav-drawer { top: 78px; }` to `top: 70px;` at line 6962 to eliminate the 8px visual gap.
   - Replace undefined variables `var(--nature-*-soft)` with `var(--nature-*-pastel)` for mobile bottom navigation active badges.
   - Clean up obsolete `.qr-*` styles and consolidate duplicate hover rules.
9. Verification:
   - Run `cd frontend && npm run build` (tsc -b && vite build). It must succeed with exit code 0 and 0 TypeScript compilation errors.
   - Verify bundle size and ensure no layout breakages.
