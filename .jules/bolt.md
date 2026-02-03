## 2025-02-18 - GCS Download Optimization
**Learning:** The pattern `blob = bucket.blob(name); if blob.exists(): blob.reload()` incurs 2-3 API calls (HEAD, GET metadata). `bucket.get_blob(name)` fetches metadata and checks existence in a single GET request.
**Action:** Always prefer `bucket.get_blob(name)` when need to check existence and get metadata/content.
