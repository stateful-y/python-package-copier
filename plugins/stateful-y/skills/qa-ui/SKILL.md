---
name: qa-ui
description: "QA hub for a FastAPI backend with a TypeScript React front end: the qa review over the backend, the front end, and the HTTP contract between them. Use in place of qa when the user asks for a QA review of such a project."
---

# qa-ui

Take the folder this skill was loaded from and make it an absolute path. Read `../qa/SKILL.md` from that folder FIRST and follow it. This file states only what a front-end project adds to it or replaces in it. Everything else comes from that hub unchanged:

- the severity rubric, the exclusion and simplicity rules: hub section "Ground rules";
- the finding schema and `id` format: hub "Ground rules", "Finding format";
- multi-agent orchestration, its fallback and the `Run mode` line: hub "Orchestration";
- adversarial verification: hub "Verification rules";
- ACCEPTED, KNOWN and NEW classification and the report layout: hub "Phase 4: Report synthesis".

Hub sections this file replaces or extends: "Arguments" (dimensions, path), the spoke table, "Cost guidance" (unit counts), "Phase 0: Shared baseline" (extra manifests), and "Naming conventions" (front end).

The project profile's Front end section is required. If it is missing, say so and stop: the `qa` skill still reviews the backend.

## Arguments

`qa-ui [dimensions] [path] [--full]`

- `dimensions`: comma-separated subset of the table below, or omitted for all nine.
- `path`: for `source`, `docstrings` and `tests`, as in the hub. For `frontend-source`, a directory under the front-end source root, passed to `ts-units --path`. For `docs`, a page. `design`, `frontend-design`, `contract`, and `assets` ignore it.
- `--full`: as in the hub.

## Stacks and dimensions

The `profile` manifest names the backend. The profile's Front end section names the front-end source root and its test folder.

| Dimension | Stack | Spoke | Manifest | Mode |
| --- | --- | --- | --- | --- |
| `source` | backend | `../qa-source/SKILL.md` | QA `units source` | incremental |
| `docstrings` | backend | `../qa-docstrings/SKILL.md` | QA `units source` | incremental |
| `tests` | backend | `../qa-tests/SKILL.md` | QA `tests`, `units tests` | incremental |
| `design` | backend | `../qa-design/SKILL.md` | QA `imports` | full |
| `docs` | both | `../qa-docs/SKILL.md` | QA `docs` | full |
| `assets` | project | `../qa-assets/SKILL.md` | none | full |
| `frontend-source` | front end | `../qa-ui-frontend-source/SKILL.md` | `ts-units` | incremental |
| `frontend-design` | front end | `../qa-ui-frontend-design/SKILL.md` | `ts-imports` | full |
| `contract` | both | `../qa-ui-contract/SKILL.md` | `contract` | full |

"QA" manifests are subcommands of the hub's `$QA` script, which is `../qa/scripts/qa_manifest.py`. The others are subcommands of `scripts/qa_ui_manifest.py` in this skill's folder, written `$QA_UI` below.

`surface` is not run: the public surface of such a backend is its HTTP API, which `contract` reviews.

The `tests` dimension covers the backend tests. The front-end tests are reviewed by `frontend-source`, whose units hold them with the production files of their directory; `frontend-design` and its import graph cover production files only.

## Phase 0 additions

After the hub's Phase 0 (profile manifest, profile, accepted findings), fill these options from the profile's Front end section:

```bash
python3 $QA_UI ts-units --frontend-src <source root>
python3 $QA_UI ts-imports --frontend-src <source root> --entry-point <file name>  # bare name, repeat for each entry point
uv run python $QA_UI contract --frontend-src <source root> --client <file> --types <file> --app <module>:<attribute> --env <NAME=value>
```

`contract` imports the backend from an empty directory, so the settings read no `.env`.

The QA `changed` manifest works for every incremental dimension, including `frontend-source`: `python3 $QA changed --dimension frontend-source`. If a manifest exits non-zero, stop and report, as the hub does.

## Naming per stack

- Backend reviewers receive `NAMING_CONVENTIONS` as the hub builds it.
- Front-end reviewers receive `FRONTEND_NAMING`: the front-end table of the profile's Naming section. They never receive the hub's verb table.

## Cost

Count the review agents before launching and state the total: the `TOTAL units=` line of family `units source` (once for `source`, once for `docstrings`, and again plus one consistency agent for `design`) and of `units tests`; the `TOTAL` of `ts-units`; for `frontend-design`, the `ts-units` units under the shared-parts folders plus two; one per route group plus one for `contract`; one per five docs pages; one for `assets`. Verifiers come on top, one per eight findings. Confirm a full run with the user, as the hub requires.

