# Sentinel's Journal

This journal tracks critical security learnings and vulnerability patterns found in the codebase.

## 2024-05-23 - Missing Authentication on Backend API
**Vulnerability:** The FastAPI backend endpoints (`/upload`, `/files`, etc.) were completely exposed without any authentication, allowing anyone to upload, read, or delete files.
**Learning:** Architecture documents stating that auth "is implemented" can be misleading. Always verify implementation in code.
**Prevention:** Default to secure-by-design. Implement comprehensive integration tests that specifically test for access control failures (negative testing).
