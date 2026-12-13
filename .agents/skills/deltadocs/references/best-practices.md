# Technical writing and maintenance

Use active voice, present tense, sentence-case descriptive headings, consistent
terms, short paragraphs and labeled code fences. State prerequisites before
commands and the expected result after them. Use descriptive link text; define
unfamiliar terms for the audience. Keep warnings specific and actionable.

Remove generic introductions, marketing adjectives, artificial enthusiasm,
repeated conclusions, excessive bold/admonitions/emoji and unsupported claims.
Prefer an exact behavior over “seamlessly integrates”, “powerful and robust”,
“unlock the full potential”, or “game-changing”. Do not fill missing facts with
plausible prose. A future feature belongs in a clearly marked roadmap.

## No-ai-slop review

Apply this review to generated pages and edits. The guidance below adapts the
no-ai-slop skill for documentation and works without that skill installed.
Generate from project evidence; do not ask for a draft when the task is to write
one. For edits, read the whole page and make the minimum effective changes.
Preserve the writer's vocabulary, humor, cadence, honest uncertainty, and useful
structure. Leave strong sentences alone. Keep the README's personality without
forcing every paragraph into the same shape.

Protect precise facts, necessary limitations, and technical meaning. Never invent
numbers, examples, sources, or opinions to make prose more concrete. Prefer direct
verbs and consistent terminology. Use active voice when it clarifies who does
what; ordinary technical statements such as “the command writes a file” are fine.
Test generic sentences by asking whether they could move unchanged to another
product's documentation. Cut filler or replace it with verified behavior.

### Words and patterns to remove

Avoid these words and phrases in authored prose: delve, foster, leverage,
utilize, facilitate, empower, streamline, robust, cutting-edge, paradigm shift,
game changer, this is huge, this changes everything, tapestry, realm, beacon,
multifaceted, meticulous, intricate, paramount, transformative, elevate, embark,
supercharge, harness, ever-evolving. Preserve exact commands, API identifiers,
configuration keys, product names, and necessary quotations even when they
contain these words. Quoted examples of bad prose may also contain them.

Cut empty qualifiers such as “simply”, “actually”, and “importantly”, and filler
such as “it's worth noting”, “at its core”, and “let's dive in”. Keep qualifiers
that convey real uncertainty or the writer's recognizable voice.

- **Binary contrasts and negative listings:** replace “not X, but Y” and “Not X.
  Not Y. Z.” with the positive claim. Preserve comparisons needed to explain
  actual technical differences.
- **Throat-clearing, faux insights, and rhetorical setups:** remove “Here's the
  thing”, “What everyone misses”, and self-answered question-and-answer hooks.
- **Colon reveals:** replace dramatic reveals with plain sentences. Keep colons
  for lists, labels, and quotations; use sentence case where appropriate.
- **Superficial analysis and importance puffery:** remove trailing “highlighting”
  or “underscoring” claims and “marks a pivotal moment”. State the behavior or
  consequence supported by evidence.
- **Interpretive metadiscourse:** remove “The key point is”, “As you can see”, and
  commentary telling readers how important the preceding sentence is.
- **Weasel attribution:** name the supporting source or remove the unsupported
  claim. Ask for evidence only when the missing claim is necessary to the task.
- **Fake-strong verbs and synonym cycling:** prefer clear verbs, including “is”
  and “has”, and repeat the correct technical term instead of rotating synonyms.
- **Dramatic fragments and robotic rhythm:** remove stacked punchy fragments and
  repeated sentence shapes. Preserve clear, distinctive changes in pace.
- **Fake-profound kickers and recap endings:** delete mic-drop metaphors and
  repeated summaries. End on a concrete fact, takeaway, or next action.
- **Formatting slop:** remove decorative emoji headings, scattered bold, tiny
  sections, and lists better expressed as prose. Keep useful code, procedures,
  tables, and navigation structure.
- **Em-dash overuse:** use none in short copy and only one or two in longer
  drafts when they improve clarity. Avoid decorative clusters.

### Final check

Read the whole draft after writing or editing. Check that:

1. Meaning, verified facts, exact identifiers, and necessary caveats survive.
2. The writer's voice survives without aggressive compression or uniform rhythm.
3. Sentences contribute specific information and use clear, direct verbs.
4. The vocabulary and named patterns above have been addressed.
5. Formatting serves the task and the ending adds no redundant recap.
6. The page sounds natural when read to a colleague.

Fix failures and repeat the review before delivery. Keep review notes and the
change report outside published pages; use the normal DeltaDocs completion
report rather than appending an editing report to each page.

For an explicit prose audit without rewriting, quote each offending passage,
name the pattern, and suggest a short fix. Do not rewrite, score the prose, or
claim to determine whether AI wrote it.

## Maintenance

For documentation maintenance compare changed source paths and public behavior
against the pages describing them. Check command examples, defaults, navigation,
redirects, screenshots and dependency versions. Git timestamps or commit order
can suggest drift, but shallow history and renamed paths limit conclusions.
A successful build cannot prove documentation matches implementation.
Report concrete mismatches with source evidence and fix the source documents.

Organize learning/tasks/reference/explanation using [architecture](architecture.md).
Use a table for comparable fields; a short procedure for sequential actions;
a diagram only when it clarifies relationships. Consolidate duplicated facts at
a stable reference and link to it. Preserve useful project terminology and style.

Guidance adapted in original wording from the Google developer documentation
style guide (https://developers.google.com/style), Microsoft Writing Style Guide
(https://learn.microsoft.com/en-us/style-guide/welcome/) and Diátaxis
(https://diataxis.fr/). These links are optional background; this skill's workflows
remain available offline. No external skill is bundled or required.
