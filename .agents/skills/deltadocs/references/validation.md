# Validate and review

Run `deltadocs build --strict` using the project's environment and config.
Use `--config-file PATH` for an alternate config; build --help lists engine flags.
Use serve for preview, not production output or strict validation: serve --strict
is unsupported in the pinned engine. Do not turn off validation to conceal errors.

Review source-to-output behavior: relative page links and anchors, navigation,
assets, code examples, search, excluded/draft content, URLs and llms outputs.
Run representative documented commands, API examples and project-specific checks.
External URL reachability is separate from build checks. Use only authorized
network access and do not claim remote links were checked if they were not.

Theme changes require rendered checks in light/dark modes, mobile layout and
keyboard behavior. Exercise mode-specific schemes, independent code palettes,
zero and partial tints, and site/diagram border inheritance when affected. Check
tab code and line-number gutters, sortable tables, collapsed admonitions, and
rapid Mermaid mode switches (no page reload, lost scroll, or stale render); see [accessibility](accessibility.md). Inspect generated files
to diagnose but fix the Markdown/config/template/CSS sources.

In DeltaDocs development run:

```sh
uv run python -m unittest discover -s tests -v
uv run deltadocs build --strict
uv build --no-sources
```

Use tests/smoke_wheel.py in an isolated wheel environment to verify actual
packaging. Keep bundled skill metadata and references in sync with features and
package requirements. Review all relative skill links, templates and resources.
See the repository's evaluation scenarios for separate model task assessments;
automated tests do not establish agent performance.

Finish with the changed files/behavior, commands executed and outcomes,
unresolved issues and checks skipped with reasons. Never claim a successful build
or an accessibility audit without running it.

## Output and preview acceptance

Check representative home and deep-page HTML paths, source anchors and local
assets. Inspect canonical links and sitemap URLs against `project.url`, including
the deployment subdirectory prefix. Also inspect generated LLM links when enabled.
Do not confuse a successful local root-path preview with correct subpath hosting.

When preview behavior changes, serve locally, edit a temporary fixture page and
confirm the visible content reloads. Exercise affected scripts on first load and
after instant navigation, including navigation away and back. Keep checks
proportional to the change; use disposable fixtures for deliberate invalid links
when verifying a new strict validation gate, then confirm the repaired case passes.

Compare preview and production output: drafts are preview-only, excluded pages
stay absent, and navigation-hidden pages may still be published. Inspect generated
HTML and search data; a missing sidebar entry is insufficient proof of exclusion.
Check sitemap/LLM outputs where relevant. Keep sensitive data outside docs sources.

Stop preview services started for verification and close temporary verification
tabs when finished. Do not terminate an existing user-owned service or close their
working tabs. Report browser checks, preview reloads or host checks that could not
run separately from successful build checks.
