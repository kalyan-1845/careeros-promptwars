# CareerOS — From Career Confusion to Career Clarity

> **Live Demo:** [`https://careeros-promptwars.onrender.com/`](https://careeros-promptwars.onrender.com/) (zero-setup live workspace; runs full Hybrid AI + Deterministic Career Intelligence out of the box)  
> **Chosen Vertical:** `CareerOS – AI-Powered Career Operating System` for Students & Early-Career Builders  
> Built for **PromptWars / Hack2Skill** — an integrated, stateful career execution platform that takes students from *"I don't know what role fits me"* to *"I have a targeted roadmap, verified skills, proof-of-work projects, matched opportunities, an ATS-ready resume/identity, interview readiness, and a state-aware AI Career Agent."*

### Project Structure

```text
careeros-promptwars/
├── app/
│   ├── main.py                     # FastAPI factory, GZip, CORS, SecurityMiddleware & SPA serving
│   ├── api/routes.py               # 15 FastAPI REST endpoints across all 8 blocks + workspace sync
│   ├── core/
│   │   ├── cache.py                # Thread-safe bounded LRU TTL cache shared by external services
│   │   ├── config.py               # Pydantic environment configuration & safe defaults
│   │   ├── matching.py             # Boundary-safe skill/token matcher (prevents false substring hits)
│   │   └── security.py             # OWASP headers, PII scrubber, proxy-safe rate limiter & HMAC proofs
│   ├── models/schemas.py           # Strict Pydantic v2 contracts & sanitized list validators
│   └── services/
│       ├── catalog/                # Split domain datasets (tracks, split quizzes, projects, opps, jobs)
│       ├── ai_agent.py             # Hybrid Gemini 2.5 Flash + TTL cache + deterministic fallback
│       ├── career_data.py          # Backward-compatible facade re-exporting catalog modules
│       ├── career_engine.py        # Track scoring, roadmaps, quiz grading & readiness scorer
│       ├── github_analyzer.py      # Live GitHub Proof-of-Work verifier + signed evidence tokens
│       ├── identity_interview_engine.py # ATS scoring/rewrites & mock interview rubric evaluator
│       └── jd_matcher.py           # Job Description X-Ray + 7-day closing sprint generator
├── static/
│   ├── fonts/                      # Self-hosted Latin WOFF2 fonts (zero external font origins)
│   ├── js/
│   │   ├── constants.js            # Track catalog metadata, personas & state schema defaults
│   │   ├── core_logic.js           # Pure readiness, skill boundary & outreach logic (Node-tested)
│   │   ├── export_resume.js        # Markdown/HTML resume & portable Workspace JSON export/import
│   │   ├── ui_runtime.js           # Safe DOM primitives, tabs, telemetry, API client & notifications
│   │   ├── blocks_discover_build.js # Blocks 1-4 UI (Discover, Roadmap, Quizzes, Build & GitHub Proof)
│   │   └── blocks_career_agent.js  # Blocks 5-8 UI (Opportunities, ATS, Jobs/JD X-Ray & AI Agent)
│   ├── index.html                  # Semantic, keyboard-accessible 8-block SPA shell
│   ├── styles.css                  # Responsive WCAG-aligned dark theme + local @font-face
│   └── app.js                      # Lean workspace coordinator, personas, sync & event bindings
├── tests/
│   ├── js/core_logic.test.js       # Node built-in test runner unit suite for frontend math & logic
│   ├── conftest.py                 # Isolated TestClient fixtures & rate-limit reset hooks
│   ├── test_api.py                 # Integration, security, retry/429, privacy & a11y invariant tests
│   ├── test_career_engine.py       # Unit tests for scoring, roadmaps, quizzes, ATS & readiness
│   ├── test_github_analyzer.py     # Unit tests for GitHub REST client, URL safety, cache & fallback
│   └── test_jd_matcher.py          # Unit tests for JD X-Ray lexicon extraction & 7-day sprints
├── .github/workflows/ci.yml        # Automated GitHub Actions (Node checks/tests + Python pytest)
├── Dockerfile                      # Hardened non-root Python 3.12 container with HEALTHCHECK
├── requirements.txt                # Production runtime dependencies only
└── requirements-dev.txt            # Development & test dependencies (includes pytest)
```

---

## 1. Project Overview

Students and early-career builders rarely fail from a lack of effort — they fail from **fragmentation**. Today, a student juggles separate blogs for role discovery, static spreadsheets for roadmaps, disconnected videos for learning, random GitHub repos for projects, noisy Telegram/LinkedIn feeds for hackathons, generic LLM prompts for resumes, and uncontextualized prep sheets for interviews.

**CareerOS** unifies all **8 essential career building blocks** into a single cohesive operating system powered by a shared **Student Career State Graph** and a **Hybrid AI + Deterministic Career Intelligence Engine**. Every action in one module updates the student's readiness profile and flows seamlessly into the next.

### Supported Career Tracks
1. `ai_ml_engineer` — **AI & ML Systems Engineer**
2. `fullstack_cloud` — **Full-Stack & Cloud Engineer**
3. `data_analytics` — **Data & Analytics Engineer**
4. `cybersecurity_engineer` — **Cybersecurity & AppSec Engineer**
5. `product_devrel` — **Product Engineer & DevRel**

---

## 2. Approach and Logic

### Unified Student Career State Graph & Evidence-Tiered Readiness
Instead of isolated calculators or one-off chatbots, CareerOS treats a student's journey as a live **Student Career State Graph** synchronized across all 8 blocks with transparent evidence tiers:

- **Evidence Separation**: **Self-Reported Skills** cap at **15/100**, **Quiz-Verified Mastery** contributes up to **25/100**, **Practical Roadmap Milestones** contribute up to **25/100**, and **Shipped Capstones / Verified GitHub Repositories** carry the highest weight (**35/100**). Listing a skill never automatically completes a practical milestone.
- **Explainable Career Fit**: Block 1 (`Discover`) displays exact score breakdowns (`skill_alignment + interest_alignment + baseline`) and heuristic assumptions alongside each track match.
- **Identity & Placement Feedback Loop**: ATS critiques prompt for real measured outcomes without inventing metrics, and **Block 8 (`AI Career Agent`)** distinguishes `gemini_live` vs `deterministic_fallback` vs `cached`, requests confirmation before profile mutations (`switch_track`, `add_skill`), and logs an Action History.

### Hybrid Google Gemini 2.5 Flash & Deterministic Fallback Architecture
Reliability under hackathon/production load and rate limits is a first-class design requirement:

1. **Primary Intelligent Mode (`gemini_live`)**: When `GEMINI_API_KEY` is configured, the AI Career Agent sends a structured, sanitized summary of the Student Career State Graph to **Google Gemini (`gemini-2.5-flash`)** over `httpx` with strict timeouts (`10s`, configured via `Settings.request_timeout_seconds`), returning state-aware guidance plus structured `suggested_actions` (`switch_track`, `navigate_tab`, `add_skill`, `recommend_project`, `generate_outreach`).
2. **In-Memory TTL/Keyed Response Cache (`cached`)**: Identical `(track_id, skills, completed_tasks, shipped_projects, message)` queries are served from cache to eliminate redundant LLM calls and improve latency.
3. **Deterministic Career Intelligence Fallback (`deterministic_fallback`)**: If `GEMINI_API_KEY` is omitted, a network error occurs, or Gemini returns a rate-limit (`429`) / transient `5xx` error, CareerOS seamlessly falls back to a deterministic, rubric- and catalog-driven career reasoning engine — ensuring **zero downtime, zero broken demos, and predictable offline/CI testability**.

### Prompt & AI Engineering Strategy (PromptWars & Privacy-First Design)
- **Privacy & Zero-Data-Sale Guarantees**: No third-party chat widgets, ad trackers, telemetry scripts, or unconsented SDKs (`Content-Security-Policy` locks scripts and `connect-src` to `'self'`). Before any optional outbound Gemini API call, `scrub_pii` strips emails, phone numbers, and API tokens, omits `student_name`, isolates queries inside `<user_query>` tags, and prevents cross-user cache leaks.
- **Human-in-the-Loop (HITL) Agent Guardrails**: `/api/agent/chat` outputs structured JSON `suggested_actions` (`switch_track`, `add_skill`, `navigate_tab`, `recommend_project`, `generate_outreach`), validated server-side against `TRACK_CATALOG`, and always asks explicit student confirmation before mutating profile state.

---

## 3. How the Solution Works

### System Architecture

```mermaid
flowchart LR
    UI["Web Workspace (HTML/CSS/JS)<br/>Client State + 8-Block Tabs"] -->|HTTPS JSON| SEC["SecurityMiddleware<br/>OWASP Headers + SlidingWindowRateLimiter"]
    SEC --> API["FastAPI REST Layer (/api/*)<br/>Pydantic v2 Validation & Sanitization"]
    API --> ENG["Career Engine & State Scorer<br/>(app/services/career_engine.py)"]
    ENG --> CAT["Curated Career Catalog<br/>(Tracks, Quizzes, Projects, Jobs, Opps)"]
    ENG --> GEM["Hybrid AI Agent Service<br/>Gemini 2.5 Flash -> Cache -> Deterministic Fallback"]
```

### Walkthrough of the 8 Connected Building Blocks

| # | Building Block | What It Does | How It Connects to the State Graph |
|---|---|---|---|
| **1** | **Discover** (`/api/discover`) | Evaluates student interests, existing skills, weekly hours, and career confusion notes to rank all 5 career tracks (`match_score`, matched vs. missing skills, fresher LPA range, demand signal). | Sets `recommended_track` and highlights immediate skill gaps for Block 2. |
| **2** | **Roadmap** (`/api/roadmap`) | Generates a 4-phase actionable roadmap tailored to `weekly_hours`, marking already-completed tasks and computing `completion_percent` and `next_best_action`. | Reads `current_skills` & `completed_task_ids`; guides Block 3 & Block 4. |
| **3** | **Learn & Upskill** (`/api/learn/{track_id}`, `/api/learn/quiz`) | Serves track-aligned micro-learning modules and skill verification quizzes (server-side stripped of `correct_index` before delivery). | Passing quizzes unlocks skill badges and updates verified skills. |
| **4** | **Build & Showcase** (`/api/projects/{track_id}`, `/api/github/analyze`) | Recommends proof-of-work portfolio projects AND verifies real public GitHub repositories/stars/languages into Proof-of-Work scores. | Importing GitHub repos or marking `shipped_projects` boosts Readiness Score, ATS pack, and Agent context. |
| **5** | **Opportunities** (`/api/opportunities`) | Ranks curated hackathons, fellowships, open-source programs, and grants by track fit and skill overlap. | `saved_opportunities` feeds directly into Agent outreach/prep actions. |
| **6** | **Professional Identity** (`/api/identity/ats`) | Computes an ATS readiness score, scores and rewrites weak resume bullets into metric-driven statements, detects missing track keywords, and generates a LinkedIn headline + elevator pitch. | Pulls `skills` and `shipped_projects` from the student's live workspace. |
| **7** | **Internships & Jobs** (`/api/jobs/{track_id}`, `/api/jobs/interview`, `/api/jobs/jd-match`) | Runs a live Job Description X-Ray + 7-Day Closing Sprint generator, surfaces curated roles, and runs a rubric-based mock interview evaluator. | Evaluates real JD keyword gaps and track-relevant technical & behavioral readiness. |
| **8** | **Connected AI Career Agent** (`/api/agent/chat`) | State-aware career copilot that inspects track, skills, completed tasks, shipped projects, and saved opportunities to return personalized advice and clickable UI actions. | Operates across all 7 blocks with `gemini_live`, `cached`, or `deterministic_fallback` provenance. |

### REST API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/api/health` | Service health check and Gemini/environment readiness status |
| `GET` | `/api/tracks` | List supported CareerOS tracks and metadata |
| `POST` | `/api/workspace/sync` | Single-roundtrip bootstrap sync (Roadmap, Quizzes, Projects, Opps & Jobs) |
| `POST` | `/api/discover` | Block 1: Rank career tracks from `StudentProfileInput` |
| `POST` | `/api/roadmap` | Block 2: Generate dynamic 4-phase `RoadmapResponse` |
| `GET` | `/api/learn/{track_id}` | Block 3: Fetch learning modules & sanitized quizzes (no `correct_index`) |
| `POST` | `/api/learn/quiz` | Block 3: Grade `SkillQuizSubmission` and unlock skill badge |
| `GET` | `/api/projects/{track_id}` | Block 4: Retrieve proof-of-work project blueprints |
| `POST` | `/api/github/analyze` | Block 4/6: Verify live GitHub repos, stars & skills into Proof-of-Work |
| `GET` | `/api/opportunities` | Block 5: Rank curated hackathons, programs & fellowships (`?track_id=...`) |
| `POST` | `/api/identity/ats` | Block 6: Evaluate ATS resume bullets, keywords, headline & pitch |
| `GET` | `/api/jobs/{track_id}` | Block 7: Fetch track-aligned internships, fresher roles & interview prompts |
| `POST` | `/api/jobs/interview` | Block 7: Grade mock interview response against structured rubric |
| `POST` | `/api/jobs/jd-match` | Block 7: Run Job Description X-Ray & generate tailored 7-Day Closing Sprint |
| `POST` | `/api/agent/chat` | Block 8: State-aware AI Career Agent (Gemini Live / Cache / Deterministic Fallback) |

---

## 4. Local Setup & Running Tests

### Prerequisites
- Python **3.12+**
- `pip` (or `uv`)

### Run Locally
```bash
# 1. Clone and enter the project directory
cd careeros-promptwars

# 2. Create and activate a virtual environment
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows PowerShell:
.venv\Scripts\Activate.ps1

# 3. Install dependencies
pip install -r requirements-dev.txt

# 4. Configure environment (optional GEMINI_API_KEY; works out-of-the-box without one)
cp .env.example .env

# 5. Start the FastAPI server
uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload
```
Open `http://localhost:8080` in your browser (or `http://localhost:8080/docs` for Swagger OpenAPI docs).

### Run the Test Suite
```bash
pytest -v
node --test tests/js/core_logic.test.js
```

---

## 5. Google Cloud Run One-Command Deployment

CareerOS ships with a hardened, non-root `python:3.12-slim` `Dockerfile` that automatically binds to Cloud Run's injected `$PORT` environment variable (defaulting to `8080`).

### Deploy Directly from Source
```bash
gcloud run deploy careeros \
  --source . \
  --region asia-south1 \
  --platform managed \
  --allow-unauthenticated \
  --port 8080 \
  --set-env-vars "APP_ENV=production,GEMINI_MODEL=gemini-2.5-flash,RATE_LIMIT_PER_MINUTE=60"
```

To enable live Gemini 2.5 Flash reasoning in production (prefer Secret Manager or a runtime env var):
```bash
gcloud run services update careeros \
  --region asia-south1 \
  --set-env-vars "GEMINI_API_KEY=YOUR_GEMINI_API_KEY"
```

---

## 6. Assumptions Made

1. **Stateless Backend + Client-Side Persistence for Scale-to-Zero**: To deploy cleanly on Google Cloud Run with zero external database setup or cold-start DB connection overhead, the backend is intentionally stateless while the browser workspace persists the Student Career State Graph (`localStorage`) and sends relevant state slices in each API request.
2. **Optional LLM Key with Deterministic Parity**: Because hackathon evaluators, CI runners, and free-tier quotas may lack a live `GEMINI_API_KEY` or hit rate limits, every AI-assisted capability provides deterministic scoring/coaching parity so all 8 blocks remain 100% functional offline.
3. **India Student & Early-Career Market Benchmarks**: Compensation bands (`avg_india_fresher_lpa`), academic year labels (e.g., `3rd Year B.Tech`), and entry-level job expectations reflect Indian university and tech-hiring benchmarks.
4. **Curated Starter Feed for Opportunities & Jobs**: Block 5 (Opportunities) and Block 7 (Internships & Jobs) use a curated, deterministic catalog of realistic programs and role templates rather than scraping external job boards, preventing brittle third-party failures and ensuring safe, reproducible demos.
5. **Single-Process Rate Limiting**: `SlidingWindowRateLimiter` operates in-memory per container instance (`RATE_LIMIT_PER_MINUTE`, default `60` on `/api/*` excluding `/api/health`), suitable for single-instance Cloud Run concurrency and local deployments.

---

## 7. Security, Testing & Accessibility Highlights

- **Security (OWASP & Input Hardening)**:
  - `SecurityMiddleware` injects `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy`, and a strict zero-external-origin `Content-Security-Policy` (`style-src 'self'`, `font-src 'self'`, `script-src 'self'`, `connect-src 'self'`, `object-src 'none'`, `frame-ancestors 'none'`).
  - Per-IP `SlidingWindowRateLimiter` protects `/api/*` endpoints (returning HTTP `429` with `Retry-After: 60` when exceeded, while leaving `/api/health` exempt for Cloud Run probes).
  - Pydantic v2 validators strip ASCII control characters via `sanitize_text`, enforce strict field bounds (`weekly_hours` in `2..60`, `goal_timeline_weeks` in `4..52`, `answer_text` min/max lengths), quiz delivery strips `correct_index` server-side, and `/api/learn/quiz` + `/api/github/analyze` issue HMAC-SHA256 `evidence_token` proofs verified by `/api/agent/chat` so client state cannot forge quiz or GitHub badges (`completed_task_ids` and local session state remain `localStorage`-persisted in this database-free MVP; set `EVIDENCE_SIGNING_SECRET` when scaling across instances).
  - Container runs as unprivileged `appuser` (UID `10001`).
- **Automated Testing & CI**:
  - Python (`tests/test_career_engine.py`, `tests/test_github_analyzer.py`, `tests/test_jd_matcher.py`, `tests/test_api.py`) + Node.js (`tests/js/core_logic.test.js`) provide full unit + integration coverage across all 15 endpoints, Gemini `httpx` retry/429 handling, GitHub client guards/LRU eviction, boundary-safe JD/skill matching, PII scrubbing, cross-track isolation, workspace JSON validation, production OpenAPI gating, zero-external CSP headers, and frontend `innerHTML`/SVG a11y invariants.
  - `.github/workflows/ci.yml` runs `node --check`, `node --test`, `python -m compileall`, and `pytest -v` on every push and pull request to `main`.
- **Accessibility**:
  - Semantic HTML landmarks, keyboard-navigable workspace tabs, `aria-hidden="true"` on decorative SVGs, `aria-live` status updates, focus-visible indicators, `prefers-reduced-motion` support, and responsive layouts across desktop and mobile viewports.
