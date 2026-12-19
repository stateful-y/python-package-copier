# How to change an agent skill

This guide shows you how to change a skill in the shared plugin and confirm that it still works.
The `write-shared-skill` skill adds or revises a skill with an agent, and follows these steps.

## Prerequisites

- A checkout of python-package-copier, on a branch from `main`.
- Claude Code. Codex too, for a change that could behave differently there.

## Steps

### 1. Edit the skill

Edit the files under `plugins/stateful-y/skills/<skill>/`. Follow the
[skill rules](../reference/agent-skills-plugin.md#skill-rules).

### 2. Write the evals and review the skill

Write or update `evals/evals.json` in the skill folder, as the
[eval file](../reference/agent-skills-plugin.md#eval-file) table describes. Then ask your agent to
run `write-shared-skill` on the skill: it reviews the text against its rules, and runs each eval
prompt with your version. For a change to a skill already in the plugin, it also runs each prompt
with the version on `main`.

A change to wording or layout only, with no change to a step, a mode, the description or the
report, needs no eval file.

### 3. Try it in a project

From an unrelated project, load your checkout, and run the skill:

```console
claude --plugin-dir <checkout>/plugins/stateful-y
```

In Codex, push your branch, add it as a marketplace, and run the skill in a new session:

```console
git push -u origin <branch>
codex plugin marketplace add stateful-y/python-package-copier --ref <branch>
codex plugin add stateful-y@stateful-y
```

### 4. Run the tests

```console
uv run --group tests pytest tests/test_agent_skills_plugin.py
```

### 5. Do a real local install

`claude plugin validate` passes on a broken plugin in this layout, so it proves nothing here.
Install from your checkout instead, with an empty config folder so that your settings do not
change:

```console
export CLAUDE_CONFIG_DIR=<empty folder>
claude plugin marketplace add <checkout>
claude plugin install stateful-y@stateful-y
claude plugin details stateful-y
unset CLAUDE_CONFIG_DIR
```

Confirm that the inventory lists every skill.

### 6. Open a pull request

People receive the change on their next update. No release step or downstream change is needed.

## Refresh the OpenSpec skills

Do this after an OpenSpec release, instead of editing the skills by hand. Upgrade the CLI, then run:

```console
python3 scripts/refresh_openspec_skills.py
```

Then run the tests, do a real local install, and open a pull request, as the steps above describe.

## See also

- [Agent skills plugin](../reference/agent-skills-plugin.md)
- [How to install the agent skills](install-agent-skills.md)
