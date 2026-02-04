## 2024-05-23 - GCS Optimization and Test Environment
**Learning:** `bucket.get_blob(filename)` in Google Cloud Storage Python client replaces the need for `bucket.blob(filename)` + `blob.exists()` + `blob.reload()`. It fetches metadata in a single API call (returning `None` if not found), reducing latency and cost.
**Action:** Use `get_blob` whenever you need to check existence and then access metadata or content.

**Learning:** Running tests for the backend (`app/`) in this codebase requires isolation from the root `app.py` because `app.py` shadows the `app` package when the root is in `sys.path` (which `pytest` adds by default).
**Action:** Use a temporary directory or careful `PYTHONPATH` management when running tests involving the `app` package if `app.py` is present in the root.
