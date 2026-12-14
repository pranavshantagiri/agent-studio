# Template: web app

Environment: `web-app` (Playwright MCP for UI testing). Stack default: a simple framework the idea needs (vanilla, React+Vite, or Next.js); backend only if data must persist beyond localStorage.

## Departments and owned folders
| Department | Owns | Notes |
|---|---|---|
| frontend | `src/` (components, pages), `index.html` | state, routing, forms |
| design | `src/styles/`, `src/components/ui/`, `public/` | tokens, layout, accessibility, copy |
| backend | `server/` or `api/`, `db/` | only if needed; schema, endpoints, validation |
| qa | `tests/`, `.studio/qa/` | unit tests plus Playwright end-to-end flows |

Single-owner files: `package.json`, lockfile, config (frontend owns; others request changes).

## Phases (gate in brackets)
1. **Spec**: user stories, screens, data model, non-goals. [approved]
2. **Skeleton**: scaffold, dev server, lint/test scripts, CI-style `npm test`. [app loads, tests run]
3. **Core flow**: the one primary user journey end to end. [Playwright test of the journey passes]
4. **Features**: remaining stories, empty/error/loading states. [each story has a test]
5. **Polish**: responsive layout, accessibility, performance. [Lighthouse-style checks, keyboard-only pass]
6. **Deliver**: production build, README (run, test, deploy). [build served and smoke-tested]

## Typical acceptance criteria
- `npm install && npm run dev` works from a clean checkout; `npm test` and `npm run build` pass.
- Every user story has a Playwright flow that passes; zero console errors during the flows.
- Responsive at 375, 768 and 1280 px widths; no horizontal scroll.
- Forms validate input and show clear errors; empty/loading/error states exist.
- Keyboard accessible, visible focus, labelled controls, sufficient contrast.
- No secrets in the repo; config via `.env.example`.

## Pitfalls
- Do not add a backend, auth or database unless a story needs it; localStorage is fine for single-user tools.
- Authentication, payments and third-party accounts need the user: use test stubs and flag them.
- Pin dependency versions; avoid abandoned packages.
- Playwright tests need a running dev server on a fixed port; script it (`webServer` config).
- Two departments editing the same stylesheet or router file cause conflicts; split by file.
- Visual QA: screenshot key screens at each width and review them, not just DOM assertions.
- Avoid external CDNs and fonts that make the app fail offline unless wanted.
