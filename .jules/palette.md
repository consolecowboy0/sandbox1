## 2025-02-18 - Skip Link vs Autofocus
**Learning:** Adding `autofocus` to the first input in a form (like login) steals focus on load, bypassing the "Skip to main content" link which is usually the first tab target. Users must Shift+Tab to reach it.
**Action:** When testing skip links on forms with autofocus, use Shift+Tab or ensure the test focuses the body first. Consider if autofocus is worth the a11y trade-off.
