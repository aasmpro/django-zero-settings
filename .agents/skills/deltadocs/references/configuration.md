# Configuration discovery and editing

## Read authoritative definitions

DeltaDocs accepts short top-level sections and native Zensical `[project.*]`
sections. Short sections override corresponding nested values. Within project,
name/url/author/description alias site_name/site_url/site_author/site_description.
Defaults recursively merge tables; explicit lists and scalars replace defaults.
`[project].defaults = false` disables the DeltaDocs defaults before the engine
applies its own defaults. This is used for imports.

Use the installed definitions instead of maintaining another option catalog.
The following reads every current default (including value/type information)
and the annotated optional examples without writing or overwriting a config:

```python
from importlib.resources import files
for resource in ("defaults.toml", "options.toml"):
    print(files("deltadocs").joinpath("resources", resource).read_text())
```

To inspect generated output without replacing the user's file:

```python
from deltadocs.config import generate
print(generate("full", {}))
```

`deltadocs export config basic|full` writes deltadocs.toml and refuses
non-interactive replacement. Full export is a reference, not a guarantee of
execution for every optional plugin. Check `deltadocs.runtime.prepare`,
`deltadocs.config`, the selected theme, and pinned Zensical for exact validation.
Generated configuration expands shared palette values into explicit dark/light
tables. Full exports place commented examples for missing options beside their
matching sections, using active scheme defaults for palette examples. Comments
are examples, not enabled integrations; do not append duplicate TOML tables.
No `config schema` or `config validate` command is supplied in this release.

## Sections and examples

| Path | Type, default and constraints |
| --- | --- |
| project.name | String; DeltaDocs by default. |
| project.url, author, description | Strings, omitted by default; use an absolute published URL for LLM output. |
| project.defaults | Boolean, true; false opts out of bundled defaults. |
| project.docs_dir, site_dir, dev_addr | Strings; docs, site, localhost:8000. Paths are relative to config. |
| project.watch | List of paths, empty. |
| project.strict, use_directory_urls | Booleans; false, true. CLI strict is preferred for validation. |
| project.draft_docs, exclude_docs | Pattern strings; /drafts/ and empty. Drafts are preview-only. |
| project.extra_css, extra_javascript, extra_templates | Lists, empty. Asset paths are relative to docs_dir. Script entries depend on engine support. |
| repo.name, url, edit_uri, edit_uri_template, remote_branch, remote_name | Optional strings forwarded to native repository fields. |
| repo.position | header or footer; header by default. |
| nav.items | Optional list of page strings or title-to-path/group mappings; automatic nav when absent. |
| nav.exclude | Optional pattern string mapped to not_in_nav. |
| nav.features | List; tabs, instant, top, footer. Navigation names omit navigation.; TOC names keep toc. |
| theme.name | String, deltadocs. Switching engines requires compatible palettes and extensions. |
| theme.mode | auto (default), dark, or light; initial display mode. auto follows the system; a saved visitor choice takes precedence. |
| theme.switchable | Boolean, true; false hides the display toggle and ignores saved visitor choices. |
| theme.surface_mode | translucent (default) or opaque surfaces; not display mode. |
| theme.palette.scheme | Bundled scheme name (gruvbox by default) or a complete dark/light table of scheme names. |
| theme.palette.header_text | Named palette color or hex, shared or a complete dark/light table; site header text and icons, navigation tabs, and desktop search icon. Unset by default; independent of tints and page text. |
| theme.palette.text_accent | Named color or hex, shared or complete dark/light table; shared dimmed text. Defaults to active scheme light-4 in dark mode, dark-4 in light mode. Independent of tints. |
| theme.palette.code | Bundled scheme name or inherit (default), shared or a complete dark/light table; independent code background, text, and syntax colors. Explicit schemes bypass tints. |
| theme.palette.colored_bg_tint | Optional number from 0 to 100 or a table with dark and light; strength of tinted backgrounds. |
| theme.palette.colored_fg_tint | Same format; palette foreground accents, icons, borders, and strokes; excludes base text/page colors. Defaults to 100 independently of colored_bg_tint. |
| theme.palette.diagram_colored_bg_tint | Same percentage or dark/light format; diagram fills only, inherits colored_bg_tint when omitted. |
| theme.palette.diagram_colored_fg_tint | Same format; diagram foreground accents and strokes only, inherits colored_fg_tint when omitted. |
| theme.icon_set | lucide by default; material, fontawesome, octicons, tabler, hugeicons, phosphor, remix. |
| theme.icon | Role-to-icon mapping; explicit paths override icon_set. |
| theme.language, direction | Strings, en and ltr. |
| theme.logo, favicon | Strings; assets/images/favicon.svg and assets/images/favicon.png; project assets override branding. |
| theme.features | List of engine feature flags; content.action.copy, content.code.copy, search.highlight. |
| theme.custom_dir | Optional config-relative template override directory. |
| theme.font | False or table of text/code/diagram strings; JetBrains Mono defaults. Other families may need Google Fonts access. |
| theme.palette | Table or array of tables; see palettes reference for supported colors, defaults, modes, media and toggle. |
| theme.style | border table: size/color for colored surfaces plus tab content/table grids; radius across UI surfaces. Defaults size "0", omitted color follows active text, radius "0.2rem". diagram_border inherits each field. CSS length strings; radius also allows percentages. Palette/semantic/hex colors; explicit foreground is invalid. |
| theme.diagrams | Shared palette, font, themeVariables and options; per-keyword border overrides take precedence over theme.style.diagram_border. See palettes reference. |
| theme.admonitions | Shared/per-type background color and icon shape; glyphs and collapse arrows inherit title text. Site style controls borders. Defaults include note and idea overrides. |
| footer.note, social | Lists of text/icon/url entries; default credit note, empty social list. Empty lists hide them. |
| footer.copyright, generator | Optional HTML string and boolean forwarded to engine. |
| validation | Boolean link/reference controls; inspect defaults for every flag and its default. |
| markdown_extensions | Name/options mapping or native list; inspect defaults for enabled extensions. |
| plugins | Name/options mapping or native list; defaults enable llmstxt, privacy, search, macros and minify. |
| extra | Arbitrary engine/template data, no fixed schema. |

```toml
[project]
name = "Project docs"
url = "https://example.com/project/"

[repo]
url = "https://github.com/example/project"
position = "footer"

[nav]
items = [{ Home = "index.md" }, { Usage = "usage.md" }]

[theme]
icon_set = "lucide"
surface_mode = "opaque"

[theme.palette]
scheme = "gruvbox"
primary = { dark = "light-blue", light = "dark-blue" }
```

Appearance values use independent roles: base `text` and `background` remain
unchanged; foreground tint defaults to 100. Both keys are required for tint
mode tables; finite percentages from 0 to 100, including decimals, are valid.

Border field precedence is site border, `theme.style.diagram_border`, then
per-type border. Omit color to follow active text without tinting. The literal
`color = "foreground"` is invalid.

Quote extension keys containing dots, for example `"pymdownx.tabbed"`.
TOML tables cannot be declared twice. Unknown repo/nav/footer keys raise errors;
arbitrary engine, plugin, extension and extra values can pass through without
being implemented. Search options, versioning (`extra.version`/mike), API plugins,
analytics, tags, hooks and other integrations require verification against
Zensical 0.1.5. Do not install a Python plugin and assume Zensical executes it.
Publishing is configured through the workflow, not an invented publish table.
For version differences inspect installed source and help, not newer web docs.

## Component backgrounds

Set component backgrounds independently under `[theme.palette]`. Each setting
accepts a DeltaDocs color name or hex color, shared across modes or supplied as
`{ dark = "…", light = "…" }`. Omit a setting to keep the site header tint.
Code header backgrounds cover filename labels and line-number gutters.

```toml
[theme.palette]
code_bg = { dark = "dark-0", light = "light-0" }
code_header_bg = { dark = "dark-1", light = "light-1" }
tab_header_bg = { dark = "dark-2", light = "light-2" }
table_header_bg = { dark = "dark-2", light = "light-2" }
```

These background settings are independent of `code`, which selects syntax colors.
