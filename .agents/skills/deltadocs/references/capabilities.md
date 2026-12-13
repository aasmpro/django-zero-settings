# Capability map

Use this map to find native tools before proposing a workaround. Read the linked
references for syntax, constraints and validation. Verify installed behavior:
accepted configuration and commented optional examples do not prove execution.

## Site features

| Area | Available capabilities | Reference |
| --- | --- | --- |
| Setup and CLI | Interactive seven-step setup and preview, non-interactive setup, basic/full config export, theme/workflow/skill export, build and serve | [Setup](setup.md), [Configuration](configuration.md) |
| Imports | Zensical TOML migration; setup imports MkDocs YAML, inheritance, environment values and callback names as data | [Migration](migration.md) |
| Project settings | Site metadata and canonical URL, source/output paths, preview address, watch paths, strict mode, directory URLs, drafts/exclusions, extra assets/templates | [Configuration](configuration.md) |
| Navigation | Automatic or explicit nested navigation, exclusions, tabs, instant navigation, back-to-top and previous/next links, sidebar sections, page icons | [Architecture](architecture.md) |
| Page and repository actions | Page copy, code copy, edit links, repository name/URL and header/footer placement | [Architecture](architecture.md), [Configuration](configuration.md) |
| Branding and layout | Logo, favicon, language/direction, text/code/diagram fonts or disabled font loading, eight icon sets and role overrides | [Themes](themes.md), [Markdown](markdown.md) |
| Display modes | System/light/dark initial mode, visitor switching and saved preference, opaque/translucent surfaces, mode-specific schemes | [Themes](themes.md) |
| Colors | 55 schemes in 21 families, palette arrays, primary/accent/background/text/secondary text, independent code schemes, component backgrounds, independent foreground/background and diagram tints | [Palettes](palettes.md), [Configuration](configuration.md) |
| Component styling | Site and diagram border size/color/radius; shared/per-type admonition colors/icons; diagram palettes, fonts and native options | [Themes](themes.md), [Palettes](palettes.md) |
| Footer | Ordered text/icon/link notes, social links, repository placement, copyright and generator controls | [Configuration](configuration.md), [Markdown](markdown.md) |
| Production outputs | Static HTML/assets, search data, llms.txt and llms-full.txt, font privacy downloads and minification | [Publishing](publishing.md) |
| Preview and validation | Live preview, draft banners and production exclusion, link/anchor/reference/footnote validation, strict builds | [Validation](validation.md), [Architecture](architecture.md) |
| Customization | Config-first styling; authorized extra CSS, instant-navigation-aware scripts, local icons and template overrides, exported theme inspection | [Themes](themes.md), [Markdown](markdown.md) |
| Agent integration | Install/status/update/remove, dry-run/JSON/copy/force controls, shared agent discovery paths and offline skill export | [Setup](setup.md) |

## Authoring toolbox

All syntax and examples live in [Markdown](markdown.md); use
[Authoring](authoring.md) for task-led structure and prose.

- Structure: page titles/descriptions and layout metadata, headings/permalinks,
  relative and reference links, ordered/unordered
  and definition lists, task lists, blockquotes, horizontal rules, metadata.
- Explanatory components: admonitions and custom types, open/closed details,
  nested content tabs, tables with alignment and keyboard-accessible sorting.
- Code: syntax highlighting, inline highlighting, filename titles, line numbers,
  highlighted lines/ranges, copy controls, annotations and shareable line ranges.
- Diagrams: Mermaid flows, sequence/class/state/entity relationships, journeys,
  schedules, charts, architecture and the extended diagram types listed below.
- Visual navigation: responsive grid cards, linked buttons, SVG icon/emoji
  shortcodes, palette color classes, image dimensions/lazy loading and captions.
- Text tools: footnotes, abbreviations, keyboard keys, emphasis, CriticMarkup,
  marked/inserted/deleted text, sub/superscripts and smart symbols.
- Reuse and HTML: file snippets, attribute lists and Markdown inside HTML.
  Ordinary HTML comments are stripped by default.

### Diagram selection

The shipped adapter loads Mermaid 12.4.1. The repository's authoring examples
cover these exact source keywords; beta names retain their beta status:

| Purpose | Keywords |
| --- | --- |
| Flows and relationships | `graph`, `flowchart`, `sequenceDiagram`, `classDiagram`, `stateDiagram-v2`, `erDiagram` |
| Planning and requirements | `journey`, `gantt`, `requirementDiagram`, `usecase-beta`, `kanban`, `timeline`, `gitGraph` |
| Charts | `pie`, `quadrantChart`, `sankey`, `xychart`, `radar-beta`, `treemap-beta`, `venn-beta` |
| Architecture and structure | `C4Context`, `mindmap`, `block`, `packet`, `architecture-beta`, `treeView-beta` |
| Specialized models | `swimlane-beta`, `eventmodeling`, `ishikawa-beta`, `wardley-beta`, `cynefin-beta`, `agentflow` |

Flowcharts also support a grid layout and expanded shape syntax in the shipped
runtime. Do not invent specialized syntax from a keyword alone: inspect matching
repository examples or the installed runtime before drafting it. Exact-keyword
configuration matters: `graph` differs from `flowchart`, and `stateDiagram`
differs from `stateDiagram-v2`. See [Palettes](palettes.md) for shared and per-type
configuration, precedence and native Mermaid overrides.

## Optional integrations and boundaries

The defaults list search, privacy, llmstxt, macros and minify. Inspect the pinned
engine before promising a particular plugin behavior, including macro expansion.
The full config's commented tags/blog/RSS/offline/social/API-generation plugins,
analytics, consent, versioning, redirects, lightboxes, media and other integrations
are discovery hints, not enabled or verified features. Math requires explicit
Arithmatex and a configured MathJax/KaTeX runtime; it is not on by default.
Do not claim automatic API extraction, a deploy command, or universal MkDocs
plugin compatibility. Use source-based Markdown references when appropriate.

For changes to DeltaDocs itself, audit `resources/defaults.toml`,
`resources/options.toml`, config/converter/runtime/CLI code, theme templates and
scripts, authoring examples and tests. Update the relevant skill reference and
this map alongside new features. Keep the local and packaged skill copies aligned.
