## 2025-02-18 - GCS Download Optimization
**Learning:** `bucket.get_blob(filename)` fetches metadata and checks existence in a single API call, whereas `bucket.blob(filename)` followed by `.exists()` and `.reload()` takes multiple API calls.
**Action:** Use `get_blob()` when metadata is needed immediately or existence check is required before download.
