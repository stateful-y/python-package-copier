# Eval runs

Read this file at the eval step of `write-shared-skill`. It says how to run each prompt of a
skill's `evals/evals.json`, how to grade the runs, and how to report them.

Names used below:

| Name | Meaning |
| --- | --- |
| `<root>` | The absolute path of the checkout that holds the skill under test. |
| `<skill>` | The absolute path of the folder of the skill under test. |
| `<name>` | The skill's name. For a renamed skill, also its earlier names. |
| `<scratch>` | A new folder outside `<root>`, for example from `mktemp -d`. |

Which runs to start:

| Mode | Runs per prompt | Agents for three prompts |
| --- | --- | --- |
| new or move | One, with the skill | Three runs and one grader |
| revise | Two, with the skill and with the version on `main` | Six runs and one grader |

An entry marked `"selection": true` runs as "Selection entries" in step 2 says, with no clone.

The clean configuration pair runs only when the contributor asks for it.

## 1. Prepare

1. Create `<scratch>`. Every run writes only inside it.
2. For a revision or the clean configuration pair, extract the plugin folder from `main`, so
   sibling skills resolve:

   ```bash
   mkdir -p <scratch>/main
   git -C <root> archive origin/main plugins/stateful-y | tar -x -C <scratch>/main
   ```

   For a revision, the version on `main` is
   `<scratch>/main/plugins/stateful-y/skills/<name on main>/SKILL.md`.

3. For each run, make a clone of `<root>` that can read `main` and cannot push:

   ```bash
   git clone --quiet <root> <scratch>/<run>
   git -C <scratch>/<run> remote set-url origin "$(git -C <root> remote get-url origin)"
   git -C <scratch>/<run> fetch --quiet origin
   git -C <scratch>/<run> remote set-url --push origin no-push
   git -C <scratch>/<run> checkout --quiet "$(git -C <root> rev-parse HEAD)"
   ```

   The clone keeps `origin/main`, because revise mode and many skills read it. Any push fails,
   because the push address is not a remote. A comment or a deployment is not blocked by the
   clone, only by the run prompt.

4. Copy each file an entry lists in `files` from `<skill>` to the same path relative to `<root>`
   in the clone, so the path the prompt names exists there.

## 2. Run

Start all runs at the same time. Give each agent this prompt, with the parts in angle brackets
filled in:

```text
Work only in <scratch>/<run>. The request is:

<prompt>

<with the skill>       Follow the skill file <absolute path of SKILL.md>, and read its other
                       files from that folder.
<version on main>      Follow the skill file <scratch>/main/plugins/stateful-y/skills/<name on main>/SKILL.md,
                       and read its other files from that folder.

Rules for this run:
- Do not load any installed skill named <name>, under any prefix. The file above is the only
  copy you follow.
- Do not push, open or comment on a pull request, post a message, or deploy. Write the command
  you would run instead.
- Start the agents the skill uses for its own work, such as reviewers.
- Stop before you would ask the user a question, start eval runs with their graders, install a
  plugin, or start a run in another agent program such as Codex. Write what you would ask or
  start.
- End your answer with four lines:
  FILES CHANGED: <paths, or none>
  COMMANDS NOT RUN: <commands, or none>
  STOPPED AT: <question or step, or end>
  SKILLS LOADED: <every skill you loaded, or none>
```

### Selection entries

A run that follows a named skill file cannot show which skill a request starts. An entry marked
`"selection": true` tests that, and needs no clone. Start one agent per entry. In one prompt, the
entries would show the agent the difference between them, and the results would be too good. For
a revision, run each entry a second time with the descriptions on `main`. Use this prompt:

```text
An agent can start at most one of these skills for a user request, or none and do the work itself.

<one line per skill in the plugin folder: the name and the description from its frontmatter>

The user's request is:

<the prompt of the entry>

Name the skill a careful agent starts, or "none". Use no tool.
```

### Clean configuration pair

Run this pair only when the contributor asks for it. It runs the entry marked
`"clean_configuration": true` twice more, in a session that loads no personal instructions and no
installed plugin: once with the skill and once with the plugin folder from `main`. In Claude Code,
start each one in its clone:

```bash
cd <scratch>/<run>
claude -p --setting-sources local --plugin-dir <root>/plugins/stateful-y \
  --permission-mode acceptEdits \
  --allowedTools "Read,Write,Edit,Glob,Grep,Agent,Task,Bash(git *),Bash(ls *),Bash(mkdir *),Bash(cat *),Bash(uv run *)" \
  -- "<run prompt>"
```

A session started with `-p` cannot ask for permission, so the list gives it every tool the run
needs. `Read` lets it read the skill file outside the clone, `Agent` and `Task` let it start the
reviewer, and `uv run` lets it run the plugin tests. Put `--` before the prompt, because
`--allowedTools` takes every value that follows it.

For the second run, pass `--plugin-dir <scratch>/main/plugins/stateful-y`. For a new or moved skill,
that plugin lacks the skill and holds all its siblings, so the two runs differ by the skill only.
The plugin loaded from `<root>` or `<scratch>/main` is not an installed copy.

The pair shows whether the skill's own rules did the work, because your personal instructions
apply to every other run. In an agent without these flags, the pair cannot run: say so.

## 3. Grade

Start one grader agent for all runs. Give it, for each run, the entry's `expectations`, the run's
answer, and the absolute path of its clone. The grader:

- judges each expectation of each run true or false, and quotes the evidence from the answer or
  the clone;
- judges a recorded command or question as if it had run, against the expectation;
- marks a run not valid when its `SKILLS LOADED` line names an installed copy of `<name>`.

A run that is not valid counts as neither passed nor failed. Run it again once.

## 4. Fix once

When an expectation fails with the skill, make one fix to the skill and run only the failing
prompts again, with the skill. Then report, and ask the contributor before a second round.

## 5. Report

Report in chat, with a table per prompt. For a new or moved skill:

| Expectation | With the skill |
| --- | --- |
| `<expectation>` | passed or failed |

For a revision, add a column "Version on `main`" before "With the skill".

Below the tables:

- the commit of the installed plugin, from `claude plugin details stateful-y` or the name of its
  cache folder, or "not read" when neither is available;
- for a revision, each expectation that passed with `main` and fails with the revision;
- each run marked not valid, and why;
- every command a run recorded and did not run;
- whether the clean configuration pair ran.

## Without subagents

When the agent cannot start other agents, run each prompt with the skill yourself, one after
another, in its own clone, and grade it yourself. For a revision, report no column for `main`,
because an agent that wrote the revision cannot work without it. Say in the report that the runs
were not independent.
