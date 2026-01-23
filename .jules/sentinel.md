# Sentinel's Journal

This journal tracks critical security learnings and vulnerability patterns found in the codebase.

## 2024-05-23 - Unauthenticated Backend API
**Vulnerability:** The FastAPI backend (`app/main.py`) was completely unauthenticated, allowing anyone with network access to upload, download, and delete files.
**Learning:** Separate microservices (Flask frontend, FastAPI backend) can lead to gaps where backend services are assumed to be "internal" or protected by the frontend's auth, but are actually exposed directly (e.g. via Docker ports).
**Prevention:** Always implement authentication at the service boundary. Apply "Zero Trust" principles even for internal services.
