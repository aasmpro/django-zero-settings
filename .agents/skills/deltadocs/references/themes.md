# Project themes

Inspect existing branding, audience and overrides first. Establish readable type,
content width, hierarchy, spacing and semantic colors before decoration. Choose
a [bundled palette](palettes.md) and native font/icon settings before writing CSS.
Keep effects, gradients, shadows and animation proportional to a reader's task.

`theme.mode` selects the initial display: `"auto"` (default, system preference),
`"dark"`, or `"light"`. `theme.switchable` defaults to `true`; a saved visitor
choice overrides the initial mode. Set it to `false` to hide the toggle and ignore
saved choices. In auto mode, the site still follows system preference changes.

`theme.surface_mode = "opaque"|"translucent"` controls surface transparency, not light
or dark display. Set `theme.palette.scheme` to one name for both display modes
or `{ dark = "catppuccin-mocha", light = "catppuccin-latte" }` with both keys.
The header toggle selects the corresponding scheme. Each palette array entry
also accepts a scheme mode table. Mode and palette switches refresh Mermaid
SVGs in place without reloading the page or resetting scroll position; the
existing diagram stays visible until its replacement is ready.
`theme.palette.colored_bg_tint` sets background fill strength (0–100), including
panels, buttons, admonitions, and diagrams. `theme.palette.colored_fg_tint` sets
palette-colored foreground accent, icon, border and stroke strength independently
(default 100). Base text and page background colors remain unchanged.
Both accept a number or a table with `dark` and `light`. Percentages mean the
amount of original color; 15 means 15% original color. Background and foreground
strengths both default to 100. Keep raw palette values separate from
the two tinted roles to avoid applying a percentage twice.
`theme.palette.diagram_colored_bg_tint` and `theme.palette.diagram_colored_fg_tint`
override the corresponding general tint only for diagrams; each inherits when
omitted. They accept the same percentage or dark/light format, including zero.
Use `theme.palette.header_text` for header text and icons, navigation tabs,
and the desktop search icon. It accepts a named palette color or hex color,
shared or with both `dark` and `light`; omission preserves defaults.
It is independent of palette tints and page text. Inactive tabs keep their
usual opacity. See [Configuration](configuration.md).

When extending theme configuration, inspect `theme.custom_dir` for overrides
of affected templates, including `partials/palette.html`. Update applicable
overrides with the package templates. Verify header text, navigation tabs,
and the desktop search icon in both modes and at desktop and mobile widths;
the desktop search icon uses a CSS mask rather than inherited text color.

Default text/code/diagram fonts are JetBrains Mono. `theme.font = false` disables
font loading; custom families may be downloaded by privacy at build time.
Use a project logo/favicon under docs assets and explicit icon paths when needed.

For theme/config generation and design matching, first map the requested design
to supported configuration: palettes, component colors, tints, fonts, icons,
surface mode, borders and other verified options. Implement all feasible settings
in `deltadocs.toml`. Explain any remaining gaps and ask whether to create custom
CSS for them before creating or modifying stylesheets, unless the user already
explicitly requested custom CSS. If they decline, keep the closest result possible
through configuration and explain its limits.

After custom CSS is authorized, add a small stylesheet under docs/assets/ and reference it with
`[project].extra_css = ["assets/custom.css"]`. Reuse `--color-*`,
`--md-primary-fg-color`, `--md-accent-fg-color`, `--md-default-bg-color` and
`--md-default-fg-color` after inspecting shipped styles. Variables follow palette
and display mode. Avoid hardcoded colors that break one mode or syntax contrast.

Use `[theme.style]` with `border = { size = "1px", radius = "0.2rem" }`.
Omitted color follows active text without tinting; explicit colors accept
background, primary, accent, palette names, or hex and follow foreground tint.
The literal `"foreground"` is rejected. Defaults are size `"0"` and radius
`"0.2rem"`. `diagram_border` inherits each omitted field; per-type overrides
win.

Borders apply to colored surfaces plus tab content and table grids. The header
has only a bottom border and no radius. Tab content has side/bottom borders,
no top border, and clipped bottom corners. Nested fenced code, filename bars,
and gutters have no border/radius and stay flush; other content has side
spacing. Data tables have outer borders and single internal separators, with
code line-number tables excluded. Transparent/page-colored wrappers gain no
global border. Radius still reaches their visible surfaces. Focus outlines
keep their own styling.

Selected text keeps its original foreground. Admonition icons/collapse arrows
inherit title text. Diagram comments/notes use active text in italics. Base
text and page colors remain independent of tint values; explicit border colors
use foreground tint, while omitted border colors follow text unchanged.

For template changes use `[theme].custom_dir = "overrides"` (config-relative).
Override only changed templates and extend the installed base where appropriate.
`deltadocs export theme overrides` copies the whole theme to a new directory for
inspection; full copies require manual comparison after upgrades. Never patch
site/ output or an installed Python package for a project-specific design.
Do not add another theme engine.

Scripts in extra_javascript must handle instant navigation as well as initial
load. Preserve search/nav/toggle behavior and keyboard semantics. Validate
representative components using [accessibility](accessibility.md), compare mobile
and desktop layouts, and inspect both modes before calling a theme complete.

## Initialize custom scripts across navigation

Register scripts through `project.extra_javascript`. With the shipped runtime,
`document$.subscribe(...)` runs for the current page and subsequent instant
navigation updates. `DOMContentLoaded` alone does not cover page replacement.
Initialize each element once, for example:

```javascript
(() => {
  const initialized = new WeakSet();
  document$.subscribe(() => {
    document.querySelectorAll("[data-example-widget]").forEach(element => {
      if (initialized.has(element)) return;
      initialized.add(element);
      // Initialize this element's widget here.
    });
  });
})();
```

Use the subscription when the theme runtime is available; verify loading order
for custom module/defer configurations. Register global handlers once. Where a
widget owns global listeners, timers, observers or external resources, dispose
those resources when its page is replaced before initializing the next page.
A WeakSet prevents duplicate element initialization but does not dispose resources.
Test initial load, internal navigation away and back, and repeated navigation;
check that widgets work and handlers or generated controls do not accumulate.
