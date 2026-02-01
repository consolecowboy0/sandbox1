# Bolt's Journal

## 2024-05-23 - GCS Download Optimization
**Learning:** `blob.exists()` + `blob.reload()` causes two separate API calls (HEAD + GET metadata). `bucket.get_blob()` fetches metadata in a single GET request, returning None if not found.
**Action:** Use `bucket.get_blob()` for checking existence and fetching metadata simultaneously when download is intended.
