# Sentinel's Journal

This journal tracks critical security learnings and vulnerability patterns found in the codebase.

## 2026-02-04 - Unprotected Backend API Endpoints
**Vulnerability:** The FastAPI backend endpoints (`/upload`, `/files`, etc.) were completely exposed without any authentication, allowing unauthenticated arbitrary file read/write/delete operations.
**Learning:** The separation of frontend (Flask) and backend (FastAPI) led to a gap where the backend assumed trust but didn't enforce it. Tests were mocking the service logic but not verifying access control.
**Prevention:** Enforce default-deny policies on all API endpoints. Use global dependencies in FastAPI to ensure authentication is applied to all routes by default.
