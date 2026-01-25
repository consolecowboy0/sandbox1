## 2025-02-18 - GCS Download Optimization
**Learning:** `blob.download_as_bytes()` loads the entire file into memory and `blob.exists()` + `blob.reload()` causes unnecessary API calls.
**Action:** Use `bucket.get_blob(filename)` to fetch metadata and check existence in one call. Use `blob.open("rb")` with `StreamingResponse` to stream file content, reducing memory usage to constant O(chunk_size).
