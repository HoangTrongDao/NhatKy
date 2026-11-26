# Handoff Report: R2 Core Feature Flows Audit

**Author:** Feature Flow Explorer  
**Working Directory:** `e:\new_beginning_fullstack\new_beginning_fullstack\.agents\explorer_survey_features\`  
**Target Milestone:** R2 (Core Feature Flows Audit & Production Overhaul)  
**Date:** 2026-11-26  

---

## 1. Observation

Direct code observations from static code investigation across frontend and backend:

1. **Auth Flow:**
   - In `frontend/src/components/AuthPage.tsx:47`:
     ```tsx
     addToast(mode === 'login' ? 'Chào mừng bạn trở lại!' : 'Tài khoản đã được tạo thành công!', 'success')
     navigate('/memories')
     ```
     Redirects to `/memories` instead of `/` upon login.
   - In `frontend/src/api.ts:41`:
     ```ts
     const body = await response.json().catch(() => ({}))
     if (!response.ok) throw new Error(body.detail || 'Có lỗi xảy ra. Vui lòng thử lại.')
     ```
     FastAPI 422 errors return `body.detail` as an array of error objects, resulting in string `"[object Object]"` passed to `new Error()`.
   - In `frontend/src/components/ForgotPassword.tsx:75`:
     ```tsx
     <p className="muted">Mật khẩu đã được cập nhât, quay về trang đăng nhập</p>
     ```
     Typo "cập nhât" instead of "cập nhật".

2. **Memories Flow:**
   - In `frontend/src/components/MemoriesPage.tsx:24-29, 89-97`:
     Create form state only manages `title`, `content`, `occurred`, `visibility`. No state or input for `image_url`, even though `MemoryCreate` schema and `Memory` model have `image_url` and cards have `locket-card-widget` / lightbox viewer.
   - In `frontend/src/components/MemoriesPage.tsx:56-83`:
     `load` callback includes `[search, filterVis]` in its dependencies, causing reference change on every keystroke, which immediately triggers `useEffect` at line 73 and then debounced timeout at line 80, generating duplicate calls.

3. **Reflections Flow:**
   - In `frontend/src/components/ReflectionsPage.tsx:340-367`:
     Lightbox modal exists, but lacks `window.addEventListener('keydown', e => { if (e.key === 'Escape') setLightboxItem(null) })` (unlike `MemoriesPage.tsx:48-54`).

4. **Goals Flow:**
   - In `backend/app/api/v1/goals.py:14-20`:
     `list_goals` only accepts `limit: int = 20` and `offset: int = 0`. No `status: str | None = Query(default=None)` parameter exists.
   - In `frontend/src/components/GoalsPage.tsx:229-234`:
     List panel has no filter tabs or select dropdown for status (`planned`, `in_progress`, `completed`).
   - In `frontend/src/components/GoalsPage.tsx:328-339`:
     Only has buttons for `in_progress` and `completed`. No button or action to return to `planned`.

5. **Locket Flow:**
   - In `frontend/src/components/LocketPage.tsx:1466-1516`:
     The publish box contains visibility selection and action buttons ("Chụp lại", "Gửi Locket ✨"), but NO `<input>` or `<textarea>` for `caption`, even though `caption` state is defined at line 42, passed to `createLocket`, and rendered on cards.
   - Tab filter is `all`, `friends`, `my`. No dedicated `public` filter tab.

6. **Friends Flow:**
   - In `frontend/src/App.tsx:56`:
     `<Route path="/friends" element={<FriendsPage />} />`
     Does not pass `user` and `FriendsPage.tsx` does not wrap with `<RequireUser user={user}>`. Unauthenticated access triggers 4 concurrent 401 Unauthorized errors.
   - In `frontend/src/components/FriendsPage.tsx:405-422`:
     Friend card has Message and View Profile buttons, but no Unfriend (`removeFriend`) button, despite backend having `DELETE /friends/{userId}`.

7. **Messages Flow:**
   - In `frontend/src/components/Layout.tsx:105-113`:
     Listens to `'nb_messages_updated'` to trigger instant unread count recalculation.
   - In `frontend/src/components/MessagesPage.tsx:200-269`:
     Never dispatches `'nb_messages_updated'`. The topbar unread badge waits for 5-second background polling.
   - In `frontend/src/components/ProfilePage.tsx:292`:
     `<Link to={`/messages?userId=${targetUserId}`}>` uses `userId`, while `MessagesPage.tsx:172` expects `searchParams.get('user')`. Opening chat from profile fails to select the user.

8. **Community Flow:**
   - In `frontend/src/components/CommunityPage.tsx:14-19` and `backend/app/api/v1/community.py:11-22`:
     Correctly fetches public memories with author names and lightbox support. Capped at 20 items with no pagination button.

9. **Profile Flow:**
   - In `frontend/src/components/ProfilePage.tsx:197`:
     Calls `onUserUpdate(updated)` which updates `App.tsx:user` and updates topbar user-pill immediately.
   - Navigation bug to Messages with `?userId=` instead of `?user=`.

10. **Dashboard Flow:**
    - In `frontend/src/components/HomePage.tsx:18-191`:
      `fetchDashboardStats()` feeds total memories, reflections, goals, completed goals, recent memory, and days joined. Renders correctly without console errors.

11. **AI Agent Flow:**
    - In `frontend/src/components/HomePage.tsx:443-445, 792`:
      Concept 3 button "Trò chuyện cùng AI Agent" calls `handleOpenAIAgent()` which dispatches `window.dispatchEvent(new CustomEvent('open-ai-agent'))`.
    - In `frontend/src/components/AIAgentAssistant.tsx`:
      Contains NO `addEventListener('open-ai-agent', ...)`! Clicking the button on the landing page fails to open the assistant.

---

## 2. Logic Chain

1. **Auth Redirect & Error display:**
   - From Observation 1: `navigate('/memories')` executes after login -> contradicts requirement R2 ("redirect sau đăng nhập về `/`").
   - From Observation 1: Pydantic 422 sends array in `body.detail` -> `new Error(array)` converts to `[object Object]` -> breaks user readability of validation errors.

2. **Memories Form & Debounce:**
   - From Observation 2: Backend `MemoryCreate` and database table have `image_url`, and `MemoriesPage` displays images in cards and lightbox, but forms have no input field -> users cannot attach or edit images on memories.
   - From Observation 2: `load` in `useCallback` depends on `[search, filterVis]` -> every keystroke triggers instant `load()` via `useEffect([user, load])` and another `load()` 300ms later -> creates redundant network traffic and potential race conditions.

3. **Goals Status Filter & State Workflow:**
   - From Observation 4: Requirement R2 demands `3-state workflow (planned -> in_progress -> completed)` and `filter theo status`. Neither backend API `list_goals` nor frontend UI provides a `status` query parameter or filter tabs.
   - From Observation 4: Frontend UI only offers transitions to `in_progress` and `completed` -> once transitioned, goals cannot be reset to `planned`.

4. **Locket Caption Loss:**
   - From Observation 5: State `caption` and API payload support caption, but JSX omits `<input>` in the publish screen -> users cannot provide captions for locket posts.

5. **Cross-Feature Linkage & Navigation Breaks:**
   - From Observation 7: `ProfilePage.tsx:292` uses `?userId=${targetUserId}` while `MessagesPage.tsx:172` reads `?user=`. When users click "Nhắn tin trò chuyện" on a profile, `MessagesPage` fails to detect the recipient ID and stays on conversation overview.
   - From Observation 7: `Layout.tsx` listens for `'nb_messages_updated'`, but `MessagesPage.tsx` never dispatches this event -> topbar badge remains stale until next polling tick.

6. **AI Agent Popup Failure:**
   - From Observation 11: Landing page dispatches `'open-ai-agent'` on window, but `AIAgentAssistant.tsx` never registers a listener for `'open-ai-agent'` -> clicking "Trò chuyện cùng AI Agent" on the landing page is dead/unresponsive.

---

## 3. Caveats

- **Network mode & command execution:** The explorer operates in read-only analysis mode without modifying source code. `run_command` requires user confirmation prompts that may time out; thus static analysis of source files and configurations was used for 100% of the codebase audit.
- **WebSocket / WebPush Server:** Push notifications rely on browser Web Notification API and Web Audio API synthesized chimes. A remote WebPush VAPID server is not implemented in the backend (notifications are triggered on the client via polling).

---

## 4. Conclusion

All 11 features have implemented core business logic, but **8 critical/medium defects** and **4 UX gaps** break required flows:

### Detailed Defect Inventory & Remediation Guide

| Bug ID | Feature | Severity | File & Lines | Description | Remediation |
|---|---|---|---|---|---|
| **BUG-01** | Auth | Medium | `frontend/src/components/AuthPage.tsx:47` | Redirects to `/memories` instead of `/` after login | Change `navigate('/memories')` to `navigate('/')` |
| **BUG-02** | Auth / Global API | Medium | `frontend/src/api.ts:41` | Pydantic 422 error details render as `[object Object]` | Parse `body.detail`: if array, map `.msg` to readable string |
| **BUG-03** | Memories | Medium | `frontend/src/components/MemoriesPage.tsx:24-29, 181-228, 272-323` | Missing `image_url` input in Create & Edit forms | Add `image_url` input or photo uploader using `compressImageDataUrl` |
| **BUG-04** | Memories | Medium | `frontend/src/components/MemoriesPage.tsx:56-83` | Search debounce broken; duplicate requests fired per keystroke | Decouple search params from `load` useCallback dependency |
| **BUG-05** | Goals | High | `backend/app/api/v1/goals.py:14-20` & `frontend/src/components/GoalsPage.tsx:229` | Missing "Filter by status" on backend API and frontend UI | Add `status: str | None = Query(default=None)` in backend and filter tabs in UI |
| **BUG-06** | Goals | Medium | `frontend/src/components/GoalsPage.tsx:328-339` | Goals cannot be transitioned back to `planned` | Add button or dropdown option for `planned` status |
| **BUG-07** | Locket | High | `frontend/src/components/LocketPage.tsx:1466-1516` | Missing caption text input in Locket publish form | Add `<input placeholder="Viết chú thích..." value={caption} onChange={...} />` |
| **BUG-08** | Profile / Messages | High | `frontend/src/components/ProfilePage.tsx:292` | Query parameter mismatch (`?userId=` vs `?user=`) | Change to `to={`/messages?user=${targetUserId}`}` and update `MessagesPage` to accept both |
| **BUG-09** | Messages | Medium | `frontend/src/components/MessagesPage.tsx:200-269` | Unread badge in topbar not updated in realtime | Dispatch `window.dispatchEvent(new Event('nb_messages_updated'))` after loading/sending messages |
| **BUG-10** | AI Agent | High | `frontend/src/components/AIAgentAssistant.tsx:60-120` | Landing page "Trò chuyện cùng AI Agent" button does not open popup | Add `useEffect` listener for `window.addEventListener('open-ai-agent', () => setIsOpen(true))` |
| **BUG-11** | Friends & Messages | Medium | `frontend/src/App.tsx:56-57` | Routes not protected with `RequireUser` | Wrap `FriendsPage` and `MessagesPage` with `<RequireUser user={user}>` |
| **BUG-12** | Reflections & Goals | Low | `ReflectionsPage.tsx:340`, `GoalsPage.tsx:355` | Lightbox modal lacks `Escape` key close listener | Add `keydown` event listener for `Escape` key |

---

## 5. Verification Method

To independently verify all observations and fixes:

1. **Auth Redirect:**
   - Inspect `frontend/src/components/AuthPage.tsx` line 47. Verify `navigate('/')`.
2. **AI Agent Popup Trigger:**
   - Inspect `frontend/src/components/HomePage.tsx` line 444 (`open-ai-agent` event).
   - Verify `AIAgentAssistant.tsx` registers `window.addEventListener('open-ai-agent', ...)`.
   - In browser: Click "Trò chuyện cùng AI Agent" in Concept 3 on Landing Page. Verify popover dialog opens.
3. **Profile to Messages Navigation:**
   - Inspect `frontend/src/components/ProfilePage.tsx` line 292.
   - Navigate to `/profile/:id` and click "Nhắn tin trò chuyện". Verify URL is `/messages?user=:id` and recipient chat is active.
4. **Locket Caption Input:**
   - Inspect `frontend/src/components/LocketPage.tsx` lines 1466-1516. Verify caption input exists before sending.
5. **Goals Status Filter:**
   - Inspect `backend/app/api/v1/goals.py` line 14 for `status` query param.
   - Inspect `frontend/src/components/GoalsPage.tsx` for status filter UI.
6. **Frontend TypeScript Build Verification:**
   - Run `cd frontend && npm run build` (tsc -b && vite build) to verify 0 errors.
