## 2025-02-19 - Initial Journal
**Learning:** Initializing Bolt journal.
**Action:** Document critical performance learnings here.

## 2025-02-19 - Python Package Shadowing
**Learning:** The root file `app.py` shadows the `app/` package, causing `ModuleNotFoundError` in tests that import `app.main`. Renaming `app.py` is considered a breaking change.
**Action:** Use a temporary test environment or specific PYTHONPATH configuration to isolate the package during testing, rather than modifying the file structure.
