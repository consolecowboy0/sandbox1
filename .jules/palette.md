## 2025-02-18 - Accessibility: Color Contrast and Flash Messages
**Learning:** Default Tailwind colors (like `red-500` and `green-500`) often fail WCAG AA contrast requirements when used with white text. `red-600` and `green-700` are safer choices for alerts.
**Action:** Always verify contrast ratios for alert backgrounds and include `role="alert"` for dynamic notifications.
