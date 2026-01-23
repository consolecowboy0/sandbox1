## 2025-02-18 - Accessibility Anti-Pattern: Fake Buttons
**Learning:** The dashboard uses `div` elements with `cursor-pointer` for the Dropbox widget, creating an inaccessible "fake button" that is invisible to screen readers and keyboard users.
**Action:** When refactoring, prioritize converting these to semantic `<button>` or `<label>` elements before adding new features.
