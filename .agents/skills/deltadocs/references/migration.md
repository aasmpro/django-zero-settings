# Migration

Inventory source configuration, pages, assets, template overrides, plugin
behavior, redirects and deployment. Establish a successful baseline build when
possible and preserve source files. Compare behavior, not just parsed keys.

`deltadocs migrate existing.toml` converts native Zensical TOML beside its source.
`--output converted.toml` must stay in the source directory to preserve relative
paths. Source replacement is forbidden; existing destinations require interactive
confirmation. Comments/formatting are not retained, and Markdown/assets are not
copied. Converted config retains theme and plugin/list forms and sets
`[project].defaults = false`; conversion does not automatically redesign a site.

`deltadocs setup` also imports MkDocs YAML with safe data-only handling of
INHERIT, !ENV and Python callback names. It does not import Python objects;
unsupported tags and TOML-inexpressible nulls fail explicitly. Never print
resolved environment secrets into docs or an implementation report.

To adopt DeltaDocs appearance explicitly, opt into defaults, set
`[theme].name = "deltadocs"`, and select a bundled scheme together. Preserve
custom fonts, nav, assets and overrides intentionally. See
[configuration](configuration.md) for merge rules.

## Other engines

For another documentation engine there is no universal importer. Reuse plain
Markdown and assets, inventory unsupported directives/MDX, and rewrite only the
necessary constructs using [Markdown](markdown.md). Do not promise compatibility
for unimplemented directives or assume all MkDocs plugins run in Zensical.

Build using `deltadocs build --config-file converted.toml --strict`. Compare
page count, routes, headings, links, search, drafts, code, diagrams and branding
before switching the project's CI or deleting the old configuration.

## Acceptance before cutover

Build a representative baseline with the existing documentation tool and compare
it with DeltaDocs in separate temporary output directories. Include the homepage,
a deep page, source anchors, navigation, search results, code/diagrams, downloads,
canonical URLs, sitemap base paths and any required redirects. Check generated
API pages or other generated content explicitly, not just handwritten Markdown.
Run required generators before the new build and keep their ownership clear.

Inventory each plugin, hook, template override and custom script. Classify each
as verified working, replaced by a verified equivalent, intentionally removed by
the user, or an unresolved blocker. Compare actual rendered/output behavior;
accepted configuration and a strict build do not establish feature parity.
Missing required functionality blocks cutover until resolved or explicitly
accepted by the user. Preserve the existing publishing path during evaluation.

Switch CI and publishing only after required cases pass. Remove old dependencies
and configuration only when the retained workflow no longer needs them. Report
remaining differences and checks that could not run; do not silently narrow the
migration's requirements. Deployment authorization remains separate.
