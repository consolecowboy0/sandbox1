# Sentinel's Journal

## 2024-05-21 - Missing Backend Authentication
**Vulnerability:** The FastAPI backend endpoints were completely public with no authentication mechanism, despite architectural documentation suggesting API Key protection.
**Learning:** Never assume security controls exist based on documentation or memory alone. Verification of the actual code is mandatory.
**Prevention:** Enforce security controls at the framework level (e.g., global dependencies in FastAPI) and use "secure by default" configuration that fails if secrets are missing.
