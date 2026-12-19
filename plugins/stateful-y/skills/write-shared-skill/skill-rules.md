# Rules for a shared skill

Every skill in the plugin follows these rules. The writer applies them, and the reviewer cites
them by section heading. The repository tests check the rules marked "(tested)".

## 1. Place

- A skill is in the plugin when stateful-y deliberately shares it. A skill for one repository stays
  in that repository. A skill for one person stays in that person's user-level skills.
- Before adding a skill, list `plugins/stateful-y/skills/`. If a skill there covers most of the need,
  extend that skill.
- A rule that holds in one repository goes in that repository's project profile,
  `.claude/qa-profile.md`. A skill whose behaviour varies by repository reads the profile when it
  exists, and works without it.
- A skill names no downstream repository. (tested)
- A skill names no machine path and no old location of a shared skill. `.claude/commands` alone is
  allowed, because the QA family audits that folder in each project. (tested)
- A skill taken from another project has a `NOTICE.md` in its folder, with its source and license.

## 2. Frontmatter and description

- `name` equals the folder name. (tested)
- The name is a verb and an object, clear on its own, such as `write-shared-skill`.
- The description says what the skill does, then when to use it, in a sentence that starts
  "Use when". Name the requests that should start it, in the words a user would type. Agents
  choose a skill from this text only.
- When a nearby request belongs to another skill, add a sentence that starts "Do not use".
- A description that holds ": " is quoted, because an unquoted one makes the frontmatter invalid
  YAML and a strict parser drops the skill. (tested)

## 3. Structure

- `SKILL.md` follows this order: the purpose in one short paragraph, then the modes or arguments,
  then the steps in order, then the report.
- Each step says what to do and when to stop. A step that waits for the user says so.
- Detail that only some runs need goes to `references/`, and `SKILL.md` says when to read it.
- Every file `SKILL.md` names exists. (tested for `references/`, `assets/` and `scripts/`)
- Each idea appears once. A rule that another skill states is read from that skill, not copied.
- The report says what was done, what was not done, and how the work ran.

## 4. Both agents

Claude Code and Codex both load this plugin, so a skill works in either one.

- **Bundled files.** The agent's working directory is the project, so a bare relative path does
  not resolve. Take the folder the skill was loaded from, make it an absolute path, and use that
  path in every command.
- **Reviewer agents.** A reviewer does not inherit that folder. Pass absolute paths in its prompt.
- **Other skills.** Name them by the bare name, not by a command. A skill that builds on another
  reads it from its sibling folder, and never holds a copy.
- **Tools only one agent has.** State what to do when the tool is missing, and have the report say
  how the work ran.

## 5. Language

- No file of the skill holds an em dash or an en dash. Use a comma, a colon, parentheses or a new
  sentence. (tested)
- Use plain words, for readers who are not native English speakers. When a term is needed, say
  what it means the first time it appears.
- Keep sentences short, with one statement each. A sentence over 25 words needs a reason. A code
  span counts as one word.
- State things literally. Use no metaphors, analogies or other figures of speech.
- Use one name per concept, and the same name everywhere in the skill.
- Prefer lists and tables to long runs of prose.
- Give the reason for a rule, in place of capital letters or words such as "critical". A reason
  lets the agent apply the rule to cases the text does not list.
- Address the agent with verbs in the imperative: "Run the tests", not "The tests should be run".

## 6. Evals

- A new or revised skill has `evals/evals.json` in its folder. The reference page of the plugin
  describes the format. (tested when the file exists)
- A form-only edit changes wording or layout only, and no step, mode, description or report. It
  is not a revision and needs no eval file.
- A generated OpenSpec skill has no eval file.
- Write three to five prompts. Each prompt is a request a user would type, with the details a real
  request has.
- At least one prompt is a case where the skill must stop or refuse. Examples: the wrong place,
  an empty input, a missing precondition.
- Each expectation is a statement a grader can judge true or false from the run's output or its
  records.
- Each expectation fails without the skill. An expectation that passes with no skill tests nothing.
