## 2025-02-19 - GCS Object Retrieval Optimization
**Learning:** `bucket.get_blob(name)` is more efficient than `blob(name).exists()` + `blob.reload()` because it combines existence check and metadata fetch into a single API call.
**Action:** Use `get_blob()` when you need metadata or existence check before operations.

## 2025-02-19 - Testing with Root Module Shadowing
**Learning:** When `app.py` in root shadows the `app/` package, `pytest` fails with `ModuleNotFoundError`.
**Action:** Copy `app/` and `tests/` to a temporary directory to isolate them from the root `app.py` for testing.
