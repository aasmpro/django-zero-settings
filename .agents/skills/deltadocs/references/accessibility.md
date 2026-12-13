# Accessible documentation and themes

Target WCAG 2.2 AA: ordinary text contrast at least 4.5:1; large text at least
3:1; relevant non-text controls/indicators at least 3:1 against adjacent colors.
Large text means at least 18pt or 14pt bold (approximately 24px or 18.7px bold).
Measure final rendered colors, including tints and transparency, in both modes.
Contrast checks alone do not establish WCAG conformance.

Inspect hierarchy, line length, typography, spacing and zoom/reflow. Preserve
semantic headings, useful alt text, table headers, descriptive link labels,
visible focus and keyboard operation. Do not encode state in color alone.
Do not remove outlines or replace controls with inaccessible clickable elements.

Preview navigation, header/footer, search, buttons, forms, code blocks and inline
code, tables/sort controls, admonitions, tabs, Mermaid diagrams, syntax colors
and mobile menus. Test Tab/Shift-Tab, activation, escape/closing where relevant,
focus visibility and reading order. Test desktop/mobile widths and 200% zoom.
Provide a text explanation for a diagram; label icons and non-obvious controls.
Scrollable diagram wrappers need keyboard focus and a visible focus style.

Automated audits can identify some issues; manual keyboard and screen-reader
checks remain useful. Report exactly what was tested and unresolved issues.
Reference: https://www.w3.org/TR/WCAG22/ (optional online background).
