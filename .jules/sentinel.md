# Sentinel's Journal

This journal tracks critical security learnings and vulnerability patterns found in the codebase.

## 2026-02-01 - Missing API Key Authentication in FastAPI Backend
**Vulnerability:** The FastAPI backend endpoints were completely exposed without any authentication, despite expectations. The code lacked any `Depends` or middleware to verify the API key.
**Learning:** Existence of config variables (like `BUCKET_NAME`) does not imply security is implemented. Tests passed previously because they only checked the "happy path" and didn't verify that unauthorized requests were blocked.
**Prevention:** Enforce security dependencies at the global `FastAPI` app level (`app = FastAPI(dependencies=[Depends(get_api_key)])`) to ensure no endpoint is accidentally left exposed. Always include negative test cases for missing/invalid authentication in the test suite.
