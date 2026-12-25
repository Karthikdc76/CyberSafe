# CyberSafe Standalone Frontend (HTML5, CSS3 & Vanilla JS)

Decoupled frontend migrated 1:1 from the existing CyberSafe templates, preserving the exact color palette, typography, layout, spacing, icons, animations, responsive breakpoints, forms, and interactions with zero frameworks and zero Django template dependencies.

## Structure

- `index.html`, `awareness.html`, `analyzer.html`, `learning.html`, `learning-detail.html`, `quiz.html`, `quiz-result.html`, `certificate-verify.html`, `dashboard.html`, `about.html`, `contact.html`, `privacy.html`, `login.html`, `register.html`
- `css/style.css` — Exact design system tokens, layout sheets, components, and animations
- `css/responsive.css` — Exact responsive breakpoints (`960px`, `640px`)
- `js/api.js` — Centralized `fetch()` API client & configurable endpoint paths (matches existing backend routes 1:1; no invented endpoints)
- `js/auth.js` — Authentication & local progress state helper (supports session cookies or Bearer token for Java Spring Boot)
- `js/data.js` — Static content snapshot exported from the existing backend seed data
- `js/main.js` — Navbar, mobile drawer, scroll reveal, scam analyzer, learning detail renderer, quiz engine, result/certificate view, verification lookup, dashboard, and contact form
- `assets/icons/favicon.svg` — Existing SVG icon copied verbatim
- `assets/images/` — Reserved for static image assets (none currently used)

## Connecting to Java Spring Boot (or Another Backend)

Open `js/api.js` and configure `BASE_URL` (or set `window.CYBERSAFE_API_BASE_URL = "http://localhost:8080"` before loading `js/api.js`). Enable CORS on your backend with `allowCredentials(true)` if using session cookies, or return `{ token, user }` for Bearer JWT authentication.

### Existing Endpoints Mapped in `js/api.js`
- `GET /api/health/`
- `POST /api/analyze/`
- `DELETE /api/analyses/{id}/`
- `POST /learning/{slug}/complete/`
- `POST /quiz/submit/`
- `POST /quiz/result/{attemptId}/certificate/`
- `GET /certificate/{certificateId}/download/`
- `GET /certificate/verify/{certificateCode}/`
- `POST /login/`, `POST /register/`, `POST /logout/`, `POST /contact/`
