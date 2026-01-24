# Sentinel's Journal

This journal tracks critical security learnings and vulnerability patterns found in the codebase.

## 2024-05-22 - [Critical] Unauthenticated Backend API
**Vulnerability:** The FastAPI backend (`app/main.py`) exposed file upload and deletion endpoints without any authentication.
**Learning:** The project structure separated the Flask dashboard (`app.py`) from the FastAPI backend (`app/`), potentially leading to an assumption that the backend was internal or secured elsewhere.
**Prevention:** Always verify authentication on all exposed endpoints, especially those capable of state modification (POST/DELETE). Use `Depends` in FastAPI to enforce security globally or per-router.
