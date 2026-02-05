# Sentinel's Journal

This journal tracks critical security learnings and vulnerability patterns found in the codebase.

## 2025-02-18 - Backend Authentication Gap
**Vulnerability:** The FastAPI backend endpoints were completely exposed without authentication, assuming network isolation or obscurity.
**Learning:** Service-to-service or backend APIs must enforce their own authentication (Zero Trust).
**Prevention:** Apply `APIKeyHeader` dependency globally to the FastAPI app from the start. Use `secrets.compare_digest` for verification.
