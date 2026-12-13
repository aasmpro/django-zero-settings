# Documentation architecture

Choose pages around audience and user journeys. Apply Diátaxis pragmatically:
tutorials teach through a complete learning experience; how-to guides solve a
specific task; reference records exact facts; explanation develops understanding.
Do not mix a long conceptual essay into the middle of a procedure.

A small library can use index.md, getting-started.md, usage.md and reference.md.
A complex system may need tutorials/, guides/, reference/, concepts/,
architecture/, troubleshooting/ and changelog.md. Create sections only when
there is content and a maintenance owner; avoid deep nesting and duplicate facts.

Inventory current pages, inbound links and navigation before moving anything.
Keep stable filenames where possible. Update relative Markdown links, snippets,
images and nav entries together. Use verified redirect mappings when preserving
published URLs matters; test generated routes. Do not move generated HTML.

Navigation is optional and automatic when omitted. Explicit navigation:

```toml
[nav]
items = [{ Home = "index.md" }, { Guides = [{ Install = "guides/install.md" }] }]
```

For new or regenerated navigation, use left-sidebar section headings and page
icons by default. Add `"sections"` to `[nav].features` and use titled groups in
`nav.items`. Set meaningful page icons in Markdown front matter, for example:

```yaml
---
icon: lucide/book-open
---
```

Use verified icon names from the configured icon set. Enable page edit buttons
with `"content.action.edit"` in `[theme].features`. Configure `[repo].url` and,
where needed, `edit_uri` or `edit_uri_template` against the actual repository,
branch and documentation path; verify the generated edit destination. If that
information is unavailable, ask for it instead of inventing an edit URL.
Preserve other feature flags when updating these lists: explicit lists replace
defaults. Respect explicit requests to omit icons, headings or edit actions.

Paths are relative to docs_dir. `nav.exclude` controls navigation visibility,
not confidentiality. `project.exclude_docs` and `draft_docs` control output;
verify production exclusion before publishing sensitive material. Prefer keeping
private material outside published sources entirely.

Preserve repository conventions when a different structure already serves its
readers. Explain proposed moves in terms of user tasks and maintenance cost.
Build strictly and inspect previous/next links, mobile navigation and search.
