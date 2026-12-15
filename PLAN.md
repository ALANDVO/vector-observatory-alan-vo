# Product development plan

Each round completes one feature or repair. Future items are planned, not implemented claims.

## Current round

quality-analysis

## Roadmap

### skeleton — FastAPI/React skeleton with install instructions and tests

Status: done

Acceptance:
- Backend FastAPI app starts and responds to /health
- Frontend Vite/React app builds and serves
- Docker compose brings up backend + frontend + Keycloak
- README has install/run/test steps
- pytest and vitest run without errors

Implementation: `backend/app/main.py`, `backend/requirements.txt`, `backend/Dockerfile`, `frontend/package.json`, `frontend/src/main.tsx`, `frontend/src/App.tsx`, `compose.yaml`, `README.md`, `.gitignore`, `.env.example`, `pyproject.toml`, `LICENSE`, `CHANGELOG.md`, `portfolio.json`

Tests: `backend/tests/test_health.py`, `frontend/src/__tests__/App.test.tsx`

### skill-catalog — Plugin/skill catalog with search and detail view

Status: done

Acceptance:
- Backend stores plugins and skills in SQLite
- API supports pagination, filtering, search
- Frontend displays searchable catalog with detail view
- At least 3 workflows: browse, search, import from reference URL

Implementation: `backend/app/models/plugin.py`, `backend/app/schemas/plugin.py`, `backend/app/api/plugins.py`, `backend/app/db/init_db.py`, `backend/app/main.py`, `frontend/src/components/PluginList.tsx`, `frontend/src/components/PluginDetail.tsx`, `frontend/src/App.tsx`, `frontend/src/index.css`

Tests: `backend/tests/test_plugins.py`, `frontend/src/__tests__/PluginList.test.tsx`, `frontend/src/__tests__/PluginDetail.test.tsx`

### issue-tracker — GitHub issue ingestion and triage workflow

Status: done

Acceptance:
- Backend fetches and stores issues from reference repo ✅
- Frontend shows issue list with filtering by plugin/label (planned for future)
- AI-assisted triage suggestions (opt-in, labeled advisory) ✅

Implementation: `backend/app/api/github_issue.py - FastAPI routes for issue listing and ingestion`, `backend/app/services/github_issue.py - Service to fetch and store issues from GitHub API`, `backend/app/models/github_issue.py - SQLAlchemy model for GitHub issues`, `backend/app/schemas/github_issue.py - Pydantic schemas for issue CRUD and triage`, `backend/app/main.py - FastAPI app with /api/v1 prefix routing`

### quality-analysis — Content quality analysis engine (Chinese anti-slop detection)

Status: in_progress

Acceptance:
- Deterministic offline analyzer for Chinese AI patterns
- API endpoint returns structured quality report
- Frontend workflow: paste text -> get quality score + suggestions

Implementation: `backend/app/quality_analysis/analyzer.py - Deterministic Chinese pattern analyzer`, `backend/app/api/quality_analysis.py - FastAPI endpoint`, `backend/app/api/__init__.py - Router registration`, `backend/app/main.py - App wiring`

Tests: `backend/tests/test_quality_analysis.py - Unit tests for analyzer`

---

Alan Vo · [alanvo.net](https://alanvo.net) · [X: @alanvoasi](https://x.com/alanvoasi)
