# Bolt's Journal

## 2026-02-05 - GCS Download Optimization
**Learning:** The GCS `bucket.get_blob(filename)` method fetches metadata and existence status in a single API call, whereas `bucket.blob(filename)` followed by `exists()` and `reload()` requires two.
**Action:** Always prefer `get_blob()` when retrieving files to save one network round-trip.
