## 2024-05-23 - GCS Blob Retrieval Optimization
**Learning:** Using `bucket.blob(name).exists()` followed by `blob.reload()` causes 2-3 API calls. `bucket.get_blob(name)` performs the same check and metadata fetch in a single API call.
**Action:** Always prefer `bucket.get_blob()` over manual existence checks when metadata is needed immediately.
