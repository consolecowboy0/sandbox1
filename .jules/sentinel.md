# Sentinel's Journal

This journal tracks critical security learnings and vulnerability patterns found in the codebase.

## 2025-02-13 - Unauthenticated Backend Service
**Vulnerability:** The FastAPI backend service (`app/main.py`) exposed critical file operations (upload, delete) without any authentication, assuming it would only be called by the trusted dashboard.
**Learning:** In decoupled architectures, backend services must enforce their own security boundaries. Implicit trust in the caller or network isolation is a risky assumption.
**Prevention:** Apply a global authentication dependency (e.g., `dependencies=[Depends(get_api_key)]`) to the FastAPI application instance at creation time to ensure no endpoint is accidentally left exposed.
