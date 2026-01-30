# Sentinel's Journal

This journal tracks critical security learnings and vulnerability patterns found in the codebase.

## 2026-01-30 - Unprotected FastAPI Backend
**Vulnerability:** The FastAPI backend service (`app/main.py`) exposed file management endpoints (upload/download/delete) without any authentication or authorization mechanism.
**Learning:** Microservices or separate backend processes can be easily overlooked when securing the main application entry point (Flask Dashboard), assuming they are "internal" or "hidden".
**Prevention:** Always implement a "deny by default" security model. For backend services, enforce API Key authentication (or similar) globally using `dependencies=[Depends(get_api_key)]` in the `FastAPI` app initialization.
