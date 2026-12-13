# Diagnose failures

| Symptom | Check and remedy |
| --- | --- |
| Setup requires a terminal | Use interactive terminal or setup --non-interactive. |
| Config unexpectedly preserved | Existing files are protected; edit directly or confirm interactive replacement. |
| TOML parse error | Duplicate tables, unquoted dotted keys, incompatible value types; inspect exact error location. |
| Unknown scheme | Use a full scheme name such as catppuccin-mocha in theme.palette.scheme. |
| Unknown repo/nav/footer key | Read installed config resolvers; use supported short sections. |
| Plugin accepted but no behavior | Pass-through is not execution; inspect pinned Zensical compatibility. |
| Missing Markdown link/anchor | Fix relative source path or heading; rebuild strictly. |
| Font download failure | Check Google Fonts connectivity/cache or disable loading/use local assets. |
| Extra content icon failure | Check icon name, Iconify access and .cache/deltadocs/icon-theme; preserve cache offline. |
| Display mode validation error | theme.mode accepts auto/dark/light; theme.surface_mode accepts translucent/opaque. |
| Tint changes have no effect | Use colored_bg_tint/colored_fg_tint under theme.palette, with both mode keys for tables. Check active mode and playground overrides. Explicit code schemes bypass tints. |
| Appearance changes stay stale | Restart serve after Python changes, refresh browser assets, rebuild static output, and compare copied main/palette templates with bundled style partial and tint support. |
| Borders missing or doubled | Site size defaults to "0"; use CSS length strings. Check theme.style.diagram_border and per-type diagram overrides. Omit color instead of explicit foreground. Tabs and tables provide their own joined separators. |
| Blank Mermaid | Inspect browser console, unpkg reachability, syntax and instant-navigation initialization. |
| Draft missing in production | Expected under project.draft_docs; preview with serve or publish intentionally. |
| No LLM output | Set project.url; inherited llmstxt is disabled without URL unless explicitly enabled. |
| Skill conflict / modified state | Run skill status --json and inspect local edits. Back up or merge; --force affects managed edits only. |
| Broken skill link | Restore shared installation with skill install/update; unexpected links/parents are rejected. |
| Skill installed but invisible | Check current project root, discovery directory, client permissions and reload/restart requirements. |

Reproduce the smallest failure before changing dependencies. Preserve config,
customizations and unrelated files. Review source behavior rather than guessing
new flags. Record limits and partial results when a dependency or environment
prevents validation.
