# Sentinel's Journal

This journal tracks critical security learnings and vulnerability patterns found in the codebase.

## 2025-05-13 - Missing Authentication on Backend API
**Vulnerability:** The FastAPI backend (`app/main.py`) exposed sensitive file operations (upload, delete, download) without any authentication, despite documentation stating it required an `API_KEY`.
**Learning:** Implementation drifted from design/documentation. The code lacked the middleware entirely, likely due to oversight during initial setup or refactoring.
**Prevention:** Implement "secure by default" templates where auth is baked in. Enforce integration tests that specifically check for 401/403 on unauthenticated requests as part of the CI pipeline.
