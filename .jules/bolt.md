## 2024-05-22 - GCS API Optimization
**Learning:** The GCS library's `blob.exists()` and `blob.reload()` pattern creates redundant API calls (3 calls per download). `bucket.get_blob()` fetches metadata and checks existence in a single call, reducing it to 1 call + download (total 2).
**Action:** Always check if `get_blob` or equivalent "get if exists" methods are available in cloud SDKs before using separate exist/fetch calls.
