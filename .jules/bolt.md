## 2024-05-22 - [Optimizing GCS Downloads]
**Learning:** Checking `blob.exists()` before `blob.reload()` or `blob.delete()` is a redundant API call. GCS client libraries are designed to handle 404s via exceptions. Also, `download_as_bytes` loads full file in memory; `blob.open("rb")` + `StreamingResponse` is constant memory.
**Action:** Always favor `try/except NotFound` over `exists()` for GCS. Always stream large content.
