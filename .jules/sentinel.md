# Sentinel's Journal

This journal tracks critical security learnings and vulnerability patterns found in the codebase.

## 2025-02-18 - Missing Authentication & Misleading Tests
**Vulnerability:** Critical backend endpoints (`/upload`, `/files`) were completely unauthenticated, despite documentation/memory claiming otherwise.
**Learning:** The existing test suite explicitly verified that requests *without* authentication headers should succeed. This creates a false sense of security where "green tests" mean "secure", when they actually enforce insecurity.
**Prevention:** Always verify security controls (auth/authz) by writing "negative tests" (tests that expect failure when credentials are missing) first. Ensure tests mock the security layer or include valid credentials.
