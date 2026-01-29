## 2025-02-18 - GCS Download Optimization
**Learning:** `bucket.get_blob(filename)` fetches metadata and checks existence in a single API call, whereas `blob(filename)` -> `exists()` -> `reload()` requires multiple round trips.
**Action:** Use `get_blob()` when you need to verify existence and get metadata/content for a single file.
