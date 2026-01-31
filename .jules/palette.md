## 2024-05-22 - Skip Links vs Autofocus
**Learning:** Adding `autofocus` to the first input field on a page (like a login form) effectively bypasses "Skip to main content" links for keyboard users, as the browser jumps past the body-level skip link directly to the input.
**Action:** When testing skip links, ensure you test with `Shift+Tab` if `autofocus` is present, or reconsider the necessity of `autofocus` vs navigation accessibility.

## 2024-05-22 - Flash Message Accessibility
**Learning:** Flash messages often lack `role="alert"`, meaning screen readers miss critical feedback.
**Action:** Always add `role="alert"` to flash message containers for immediate announcement.
