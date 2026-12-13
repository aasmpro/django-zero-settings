# Initialize a project

Inspect README, source tree, pyproject.toml/package.json or equivalent metadata,
existing Markdown, public APIs, branding, license, repository URLs, and CI.
Python, JavaScript/TypeScript, applications, and libraries use the same static
site configuration; DeltaDocs does not infer their APIs automatically.
For an empty project choose only the pages that can be supported by real content.
For an existing repository preserve its package manager and documentation layout.

Install DeltaDocs in the existing Python environment (for uv projects,
`uv add deltadocs`). A JavaScript project still needs Python 3.11+ for the site;
it does not need a Node-based documentation engine. Do not replace its app build.

`deltadocs setup` offers seven steps: project, repository, theme, palette,
fonts, AI integration, then workflow/save. The scheme picker groups related
schemes in columns by family; arrow keys move and Enter selects. Long families
wrap to fit the terminal width. It discovers deltadocs.toml,
zensical.toml, mkdocs.yml, then mkdocs.yaml, in that order. Imports keep the
source and existing settings. Existing config/workflow replacements require
confirmation. The wizard reviews the selected settings, offers an exact generated
TOML preview, and asks for a final write confirmation; cancelling before that
write leaves configuration, pages, workflow and skill files untouched. Theme
choices separate initial display mode, visitor switching and surface transparency.
Existing mode-specific schemes can be kept without flattening them.

For automation:

```sh
deltadocs setup --non-interactive --name "Project docs" --site-url https://example.com/docs/
deltadocs setup --non-interactive --no-skill
deltadocs setup --non-interactive --skill --agents codex,claude-code
```

Non-interactive setup preserves an existing deltadocs.toml byte for byte and
creates only a missing homepage. Explicit name/URL overrides require a new
config; edit an existing config directly. `--mode full` includes explicit
defaults and commented options. `--workflow` creates a missing Pages workflow;
it does not deploy. The optional skill defaults to detected project agents or
Codex. Skill installation conflicts are reported without failing documentation
setup; automation needing the skill must run `deltadocs skill install` separately
and check its exit status.

For an existing project, `deltadocs skill install --agent claude-code` installs
without running setup. `skill status --json`, `skill update`, `skill remove`,
`--dry-run`, and `--copy` are available. Managed edits are protected unless
`--force` is explicit. Unmanaged skills (including skills CLI installs) are
never adopted automatically. Use `deltadocs export skill NEW_DIRECTORY` to
inspect the bundled skill without installing it. All skill operations are offline.

Codex, Cursor, and Gemini CLI use `.agents/skills/deltadocs`; Claude Code uses
`.claude/skills/deltadocs`; OpenCode uses `.opencode/skills/deltadocs`.
The latter two link to the shared copy with relative links, falling back to
copies when links are unavailable. These are documented discovery paths,
not a claim of model task evaluations in every client.

Configure metadata, navigation, branding and repository links after inspection;
setup cannot infer these from source. Use [architecture](architecture.md) and
[configuration](configuration.md), write a relevant homepage, then build strictly.
