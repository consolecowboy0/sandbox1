# Palette's Journal

This journal tracks critical UX and accessibility learnings.

## 2024-05-21 - Accessible Flash Messages
**Learning:** Default Tailwind colors (Red-500/Green-500) fail WCAG AA contrast requirements with white text. Red-600 passes, but Green-600 does NOT (~3:1). Green-700 is required for sufficient contrast (>4.5:1).
**Action:** Always verify contrast ratios for alert/status backgrounds. Do not assume same numeric scale implies same contrast. Use Red-600/Green-700 for white text.
