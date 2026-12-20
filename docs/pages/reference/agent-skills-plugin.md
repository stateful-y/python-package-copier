# Agent skills plugin

The plugin `stateful-y` holds the agent skills that stateful-y deliberately shares. Its marketplace is
also named `stateful-y`, so the Claude Code install id is `stateful-y@stateful-y`.

## Layout

| Path | Purpose |
| --- | --- |
| `.claude-plugin/marketplace.json` | The catalog Claude Code reads. |
| `.agents/plugins/marketplace.json` | The catalog Codex reads. |
| `plugins/stateful-y/plugin.json` | The plugin manifest. |
| `plugins/stateful-y/skills/<skill>/SKILL.md` | One skill. Discovered without a catalog entry. |
| `plugins/stateful-y/skills/<skill>/evals/evals.json` | The skill's evals: test prompts and what a grader checks. |
| `plugins/stateful-y/licenses/` | The license text of each third-party skill. |
| `tests/test_agent_skills_plugin.py` | Keeps the catalogs and skills valid. |

Copier renders only `template/`, so a generated project holds no file of the plugin. It does get
`.claude/settings.json` from `template/`, which names this marketplace and enables the plugin. The skills in
`.claude/skills/` and `.github/skills/`, here and under `template/`, are separate copies.

## Manifest and catalogs

Both catalogs name the same plugin and the same folder.

`plugin.json` serves Codex. Claude Code takes the plugin name from its catalog entry, and reads
two things from `plugin.json`:

- **`version`.** Neither `plugin.json` nor the catalog sets one. A version pins Claude Code users
  to one cached copy, so they stop receiving commits. Without one, the version is the commit.
- **Validity.** Invalid JSON stops the install.

## Third-party skills

A skill from another project has a `NOTICE.md` in its folder, with its source and license. The license
text is in `plugins/stateful-y/licenses/`, so an installed copy of the plugin holds it.

## OpenSpec skills

`scripts/refresh_openspec_skills.py` writes every generated skill: the `openspec-*` workflow
skills and the router `openspec`, which picks a workflow skill for a plain request. It takes the
text from the installed CLI, with every workflow turned on, in a temporary project with its own
home folder, so a run writes nothing outside the plugin. It copies each skill folder whole,
`references/` included, and writes each skill name without a slash in the Markdown files, because
each agent starts a skill in its own way. Do not edit these folders by hand. The script writes
`generatedBy` into the frontmatter's `metadata` block, with the CLI version.

A skill counts as generated when its frontmatter holds `generatedBy`. The script removes a
generated skill folder that the CLI no longer writes. It never removes a hand-written skill. It
stops before changing anything when the CLI writes no skill, or a skill whose name a hand-written
one already has.

`opsx-review` and `opsx-explain` are stateful-y's own extensions, so they are maintained by hand.

## Decision walkthrough

`decide` walks the user through open decisions, one point per message. It asks for each choice
in prose and uses no question tool. `plugins/stateful-y/skills/decide/references/write-up.md` holds
its templates and their format rules:

| Template | Content |
| --- | --- |
| Triage list | The numbered points and the reply line. |
| Point | Status, decisions so far, what is decided, why it matters, lettered options with pros and cons, one recommendation, the reply line. |
| Summary | One line per point with the chosen option. |

`opsx-review` marks a finding as a fork when more than one fix is reasonable, and then
continues into `decide` for the forks.

| Command | Result |
| --- | --- |
| `opsx-review <change>` | The report, then the walkthrough of the forks. |
| `opsx-review <change> --report-only` | The report only. |

## Eval file

A skill added or revised with `write-shared-skill` has `evals/evals.json` in its folder. A skill
not revised since then has none, and a generated OpenSpec skill never has one. The test checks
every eval file that exists.

| Field | Required | What the test checks |
| --- | --- | --- |
| `skill_name` | Yes | Equals the folder name. |
| `evals` | Yes | A non-empty list of entries. |
| `evals[].id` | Yes | Not checked. Names the entry in a failure. |
| `evals[].prompt` | Yes | A non-empty string: the request a run starts from. |
| `evals[].expected_output` | Yes | A non-empty string: the result in plain words. |
| `evals[].expectations` | Yes | A non-empty list of non-empty strings, each judged true or false by a grader. |
| `evals[].files` | No | Each path, relative to the skill folder, exists. |
| `evals[].selection` | No | Not checked. `true` marks an entry that tests the description: which skill a request starts. |
| `evals[].clean_configuration` | No | Not checked. `true` marks the entry to run, on request, in a session without personal instructions. |

## Skill rules

`plugins/stateful-y/skills/write-shared-skill/skill-rules.md` holds every rule a skill's text
follows. This page lists the rule on which skills belong in the plugin, and the rules the test
checks.

- A skill is in the plugin when stateful-y deliberately shares it. A skill for one repository or one
  person stays where it is.
- `name` in the frontmatter equals the folder name. A description that holds ": " is quoted.
- Every file under `references/`, `assets/` or `scripts/` that a `SKILL.md` names exists.
- A skill names no machine path, no old location of a shared skill, and no downstream repository.
  The test lists the exact text and the patterns. `.claude/commands` alone is allowed, because the QA family
  audits that folder in each project.
- No file of a hand-written skill holds an em dash or an en dash. A generated OpenSpec skill is
  not checked, because its text comes from the CLI.
- An eval file, when a skill has one, is valid as the [Eval file](#eval-file) table describes.

## Project profile

`.claude/qa-profile.md` holds a repository's own rules. The Diataxis skills, the QA family,
`pr-review` and `opsx-review` read it when it exists, and work without it. `qa-ui` requires its
Front end section. The `qa` skill's `--init-profile` option drafts one. Every section is optional
for the other skills.

| Section | Read by | Holds |
| --- | --- | --- |
| Package | QA family | The import name and source root, when detection picks the wrong package. |
| Scope | QA family, `pr-review` | Paths excluded from review. |
| Data contract | QA family, `pr-review`, `opsx-review` | Rules whose violation breaks callers. A violation is severity high. |
| Conventions | QA family, `pr-review`, `opsx-review` | Project rules, including test rules, and where they are stated. |
| Naming | `qa-source`, `qa-design`, `qa-ui` and its front-end skills | Changes to the default naming rules, and the front-end naming table. |
| Documentation | Diataxis skills | Whether the project has a notebook gallery, where notebooks live, how they run. |
| Front end | `qa-ui` and its front-end and contract skills | The source root, API modules, application, shared parts and route groups. |
| Deterministic gates | QA family, `pr-review`, `opsx-review` | Gates the manifest cannot detect. Their rules are not reported. |
| Layering | `qa-source`, `qa-design`, the `qa-ui` front-end skills, `pr-review`, `opsx-review` | The allowed import direction between subpackages, and the shared helpers. |
| Families | `qa-design` | Groups of sibling classes and the conventions they share. |
| Test suite | `qa-tests` | The systematic check suite and how it declares exclusions. |
| Library idioms | `qa-source`, `qa-ui-frontend-source` | Core libraries and what idiomatic use of each means. |
| Docs | `qa-docs`, `qa-docstrings` | Glossary, companion notebooks, API page addresses, rendered docstrings. |
| Extra categories | QA family, except `qa-assets`, `qa-ui-contract` and `qa-ui-frontend-design` | Review categories of the project, each with a severity. |

`pr-review` also passes the whole profile to each of its reviewers. The template that
`--init-profile` fills in is in the `qa` skill, under "Project profile".
