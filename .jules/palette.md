# Palette's Journal - Critical UX/Accessibility Learnings

This journal records ONLY critical insights about this application's UX and accessibility patterns.
Format: `## YYYY-MM-DD - [Title]` followed by `**Learning:**` and `**Action:**`.

## 2024-05-22 - Initial Assessment
**Learning:** The application uses Flask with Jinja2 templates and Tailwind CSS via CDN. Flash messages were identified as a key area for improvement due to poor color contrast and lack of accessibility roles.
**Action:** When implementing interactive elements like alerts, always ensure high contrast (Tailwind 600/700 shades) and proper ARIA roles (`role="alert"`), and provide dismissal controls.
