# Sentinel's Journal

This journal tracks critical security learnings and vulnerability patterns found in the codebase.

## 2025-02-19 - [Missing Backend Authentication]
**Vulnerability:** The FastAPI backend (`app/main.py`) had zero authentication, exposing all operations (upload, download, delete) to anyone with network access.
**Learning:** The project relied on "security by obscurity" or assuming the backend was internal-only, but it was exposed via Docker without protection. The separate dashboard architecture didn't account for backend security.
**Prevention:** Always implement "Defense in Depth". Every service must authenticate requests, even if intended to be internal.
