## 2024-05-23 - Module Shadowing with app.py
**Learning:** The project has `app.py` in the root and an `app/` directory. This causes `ModuleNotFoundError` or incorrect imports when trying to import from `app/` package (e.g., `from app.main import app`) because `app.py` shadows the package.
**Action:** Ensure `app/__init__.py` exists to treat `app/` as a package, allowing explicit imports. When testing, verify that imports resolve correctly.
