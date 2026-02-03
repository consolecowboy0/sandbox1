# Sentinel's Journal

This journal tracks critical security learnings and vulnerability patterns found in the codebase.

## 2024-05-22 - [FastAPI Unauthenticated Endpoints]
**Vulnerability:** The FastAPI backend (`app/main.py`) exposed sensitive file operations (upload, delete) without any authentication.
**Learning:** Even internal-facing microservices must have authentication. The lack of `__init__.py` in `app/` and the presence of `app.py` in the root complicated testing, requiring directory isolation to properly import the `app` package.
**Prevention:** Enforce mandatory `API_KEY` in configuration at startup. Use `fastapi.security.APIKeyHeader` with `secrets.compare_digest` for secure, timing-attack resistant verification.
