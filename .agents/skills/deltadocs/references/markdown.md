# Markdown and components

Defaults enable the extensions listed in installed resources/defaults.toml.
With project.defaults=false, enable the extensions actually needed. TOML names
with dots must be quoted. Use components only when they help readers; inspect
rendered behavior because extension configuration can be forwarded without execution.

| Component | Minimal syntax / requirement | Use and common mistakes |
| --- | --- | --- |
| Headings/links | `## Install`, `[Usage](usage.md#example)` | Use ordered heading levels and relative source paths; avoid ambiguous link labels. |
| Code fences | Triple backticks followed by `python`, `sh`, etc. | Label language, verify runnable examples; do not include unexplained shell prompts. |
| Highlight/inline code | `python linenums="1" hl_lines="2"` on fence; inline `#!python len(x)` | highlight + inlinehilite + superfences; line references can drift. |
| Admonitions | `!!! note "Title"` then four-space-indented body | admonition; reserve warnings for actionable risk, do not hide required steps. |
| Details | `??? note "More"` / `???+ note "Open"` and indented body | pymdownx.details; keep essential content visible. |
| Tabs | `=== "Python"` then blank line and four-space-indented content | pymdownx.tabbed alternate_style; meaningful labels, no gratuitous tabs. |
| Tables | Header, separator row, data rows | Engine table support; keep headers descriptive, escape pipe characters. Sort controls are added by DeltaDocs. |
| Task lists | `- [ ] Pending` and `- [x] Done` | pymdownx.tasklist; state must be understandable without color. |
| Footnotes | `Text[^1]` and `[^1]: Detail` | footnotes; define every reference and check reading order. |
| Icons/emoji | `:lucide-book-open:` / `:material-check:` | Configured emoji index/generator; label semantic icons, extra sets may download. |
| Definition lists | Term followed by newline and `: Definition` | def_list; use for terms, not nested procedures. |
| Keyboard keys | `++ctrl+enter++` | pymdownx.keys; specify platform differences when relevant. |
| Abbreviations | `*[API]: Application programming interface` | abbr; expand important abbreviations in prose too. |
| Attributes | `[Label](usage.md){ .md-button }` | attr_list; retain meaningful link text and keyboard focus. |
| Formatting | `==marked==`, `~~removed~~`, `^^inserted^^`, `~sub~`, `^super^` | mark/tilde/caret; do not communicate meaning by appearance alone. |
| Markdown in HTML | `<div markdown="1">` and blank lines around body | md_in_html; preserve semantics and heading hierarchy. |
| Frontmatter | YAML between `---` lines at top | Page metadata is parsed; verify each metadata field in the theme/engine. |
| Snippets | `--8<-- "path/to/file"` | pymdownx.snippets; inspect included file contents and paths; never include secrets. |

## Admonition and tabs

```markdown
!!! note "Before you start"
    Install the project's declared dependencies.

=== "Python"

    Use the Python client.

=== "CLI"

    Use the command line.
```

## Component appearance

`theme.style.border` controls site borders; diagram_border inherits per field.
Tabs have joined label/content borders with no content top border. Code blocks
inside tabs (including filenames/gutters) have no border or radius and stay
flush; non-code content has side spacing. Data tables have an outer border,
single internal separators, and rounded outer cell corners. Their sorting
controls remain keyboard-accessible. Code line-number tables are excluded.
Admonition color selects the background hue, while icons and collapse arrows
match title text. Selection keeps the original text color.

## Code annotations

With the shipped theme, `.annotate` and `.select` enable per-block controls.
Give selectable blocks stable IDs so shared line ranges survive block reordering:

````markdown
``` { .python .annotate .select #greeting linenums="1" }
print("Hello")  # (1)
```

1. Prints a greeting.
````

## Mermaid

Use a mermaid fence; SuperFences' configured mermaid custom fence and the theme
provide rendering. Add a prose equivalent for accessibility. Diagrams require
reader access to the runtime origin, currently unpkg. Keep node labels concise.

````markdown
```mermaid
graph LR
    A[Source] --> B[Build]
```
````

For wide diagrams an optional `.deltadocs-diagram-scroll` HTML wrapper can use
`tabindex="0"` and `markdown="1"`; test keyboard scrolling and focus visibility.
See [palettes](palettes.md) for mode-aware diagram colors.

## Images, cards and buttons

Use `![Meaningful description](assets/example.png)`; use empty alt only for
pure decoration. Attribute lists can add loading="lazy". Figures can provide
captions. Avoid claiming an image-lightbox plugin works without engine evidence.
Cards use `<div class="grid cards" markdown>` containing Markdown list items;
keep each card's link meaningful. Buttons use `.md-button` and optionally
`.md-button--primary` on links; do not turn navigation links into fake form controls.

## Math and optional features

Math is not enabled by default. Configure `"pymdownx.arithmatex" = { generic = true }`
and MathJax or KaTeX initialization in extra_javascript, including instant
navigation handling. A tags index also needs explicit configuration; the
striphtml default removes ordinary comment markers. Do not add a renderer or
extension just to decorate a page. Verify optional syntax and assets in the
installed version and run a strict build plus a rendered preview.

## Additional authoring tools

Standard Markdown also supports ordered/unordered lists, blockquotes, emphasis,
horizontal rules and reference links. Default `toc` adds heading permalinks;
`meta` handles page metadata. Use `icon: lucide/book-open` in page front matter
for a navigation icon. Verify other metadata fields against the installed engine.

CriticMarkup (`pymdownx.critic`) supports `{--deleted--}`, `{++added++}`,
`{~~old~>new~~}`, `{==highlighted==}` and `{>>comment<<}`. Its preprocessing can
affect fenced examples; when showing literal markers, inspect rendered output
and use escaped HTML/entities if needed. `pymdownx.smartsymbols` and
`pymdownx.betterem` are enabled too. `pymdownx.striphtml` strips ordinary comments
but keeps JavaScript event attributes by default; raw HTML needs careful review.

Code fences accept `title="example.py"` for filename labels. `hl_lines="2-5"`
highlights ranges; `.select` enables line selection alongside the copy control.
Readers activate selection, click a first line, Shift-click the last, then copy
the address-bar URL. Give blocks stable IDs. `.annotate` connects `# (1)` markers
to the numbered explanations beneath the block. Test controls after instant
navigation as well as a fresh page load.

Content tabs can contain nested tabs, code, prose and tables with correct
indentation. Use `:---`, `:---:` and `---:` table separator cells for left, center
and right alignment. Sorting toggles direction when a header is activated again;
Tab to its button and press Enter or Space. Use list nesting to express hierarchy,
not deeply nested tabs for sequential instructions.

A minimal responsive linked-card group:

```markdown
<div class="grid cards" markdown>

- **[Install](install.md)**

    Set up the project.

- **[Reference](reference.md)**

    Look up supported settings.

</div>
```

Image attributes support dimensions and lazy loading, for example
`![Diagram](assets/diagram.png){ width="640" loading="lazy" }`. Wrap images in
`<figure markdown>` with `<figcaption>` for captions. Link buttons use
`[Get started](install.md){ .md-button .md-button--primary }`.

## Icon sets and local icons

All eight sets work in content: `lucide`, `material`, `fontawesome`, `octicons`,
`tabler`, `hugeicons`, `phosphor`, `remix`. Shortcodes always include the set:
`:lucide-heart:`, `:fontawesome-brands-github:`, `:tabler-star:`. Add
`{ .color-dark-blue }` for a palette color. `theme.icon_set` changes interface
roles, not explicit content shortcodes, logo images or footer/social icons.
Individual `theme.icon` paths and per-type `theme.admonitions` icons override it.

Common interface SVGs are available offline in all sets. Additional Tabler,
HugeIcons, Phosphor and Remix SVGs download on demand from Iconify, including
explicit configuration paths, and cache beside the config under
`.cache/deltadocs/icon-theme/.icons/`. Preserve the cache for CI/offline builds.
Generated SVGs are inline; readers do not contact Iconify. A shortcode shown only
inside code does not download the icon. Missing icons fail the build; verify the
upstream name and local cache instead of assuming names match across sets.

Template overrides can provide `.icons/<set>/<name>.svg`. To register local
content SVGs, retain the DeltaDocs index/generator and add custom directories:

```toml
[markdown_extensions]
"pymdownx.emoji" = { emoji_index = "deltadocs.icons.twemoji", emoji_generator = "zensical.extensions.emoji.to_svg", options = { custom_icons = ["overrides/.icons"] } }
```

`overrides/.icons/acme/rocket.svg` becomes `:acme-rocket:`. Registered local
content icons take precedence over packaged and remote icons.

## Footer authoring

`footer.note` is an ordered list of `{ text, icon?, url? }` items. Text is escaped;
use the URL field for links. Blank text items are skipped and dividers separate
visible items. `note = []` hides the row. `footer.social` holds `{ icon, url }`
items; `repo.position = "footer"` moves the repository link out of the header and
hamburger menu. Native copyright HTML and generator visibility use
`footer.copyright` and `footer.generator`. Keep explicit icons intentional.

## Page metadata and titles

Keep front matter minimal and place it before the page body:

```yaml
---
title: Install the client
description: Install and verify the client in your project.
icon: lucide/book-open
---
```

Follow it with an explicit `# Install the client` heading. In the pinned engine,
front matter `title` controls the browser title (with the site name appended),
while an explicit H1 controls the visible content heading. An explicit navigation
label remains independent. If the H1 is absent, the content template inserts a
heading from the resolved page title. Prefer aligned titles unless a shorter
navigation label helps readers. `description` supplies the page's description
meta tag; do not promise search ranking or social metadata from this alone.

For page-specific layout, `hide: [navigation, toc]` hides the primary sidebar and
separate table of contents. `hide: [footer]` hides previous/next navigation when
enabled, not the footer's note/social row. These settings do not exclude the page
from production, search or navigation entries. Use project draft/exclusion
patterns for publication boundaries; see [Architecture](architecture.md).
Other metadata, including templates and search-specific controls, requires
verification against the installed engine before use.
