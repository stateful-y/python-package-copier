---
name: qa-ui-frontend-design
description: "Run a multi-agent QA review of the design of a TypeScript React front end for import direction between folders, cycles, dead modules, shared parts written again and consistent naming. This is the frontend-design dimension of the qa-ui skill. Use when the request contains the word QA or names qa-ui-frontend-design. Do not use for any other request to review, check or look at something, such as 'is the component structure sensible' or 'where does this belong': do that work directly. For any review of a branch or of changes before a push or merge, use pr-review. For several dimensions at once, use qa-ui."
---

# qa-ui-frontend-design

> **Chassis required.** Take the folder this skill was loaded from and make it an absolute path. Read `../qa-ui/SKILL.md` from that folder FIRST. It has you read `../qa/SKILL.md` and states what a front-end project adds. This file defines only the `frontend-design` dimension.
>
> `$QA_UI` below is the absolute path of `../qa-ui/scripts/qa_ui_manifest.py` from that folder. The hub's Phase 0 additions show how to fill the options from the project profile.

## Phase 0 manifest: import graph (`TS_IMPORT_GRAPH`)

Run `ts-imports` as the hub's Phase 0 additions show. Test files (`*.test.ts(x)`, `__tests__/`, and the `test` folder under the source root) are left out of every block. Blocks: `EDGES` between first-level directories of the source root and its top-level files, `CYCLES` among runtime edges, `NEVER_IMPORTED` modules, and `UNRESOLVED` specifiers. A non-empty `UNRESOLVED` block means the manifest missed an import form: stop and report it, as the hub does for a failed manifest.

**Layering contract (`LAYERING`).** The front-end rules of the profile's Layering section. When the profile marks them as an unconfirmed default, every finding they produce says so.

## Deterministic findings (no reviewer, no verification)

Built by the main loop from `TS_IMPORT_GRAPH` and `LAYERING`:

- Every `EDGES` line that breaks a `LAYERING` rule is one finding: category `dependency-direction`, severity `medium`, `high` when both ends are in one `CYCLES` entry. `[type-only]` edges are tolerated.
- Every `CYCLES` entry that the profile does not list under "Intended cycles" is one finding: category `dependency-direction`, severity `medium`. The evidence lists the edges that close the cycle, with one importing file each (find it with `grep -rn "from \"\.\./<target>" frontend/src/<source>`).

## Units

**Always full, never incremental:** a cross-file dimension. The path argument is ignored.

1. **Shared parts** (one reviewer per `ts-units` unit under the profile's shared-parts folders). Each also receives `SHARED_PARTS`: the modules most files under those folders import, found by counting their relative import specifiers.
2. **Dead modules** (one reviewer): the `NEVER_IMPORTED` files, plus the routing module.
3. **Naming consistency** (one reviewer): the `export` lines of every file under the source root , plus `FRONTEND_NAMING`.

## Reviewer prompts

```text
You are a front-end design reviewer for the project (chassis rules apply; return findings in the hub JSON schema, dimension "frontend-design").
UNIT: {unit} | FILES: {files} | TS_IMPORT_GRAPH: {manifest} | LAYERING: {profile rules, labelled as the default}
PROJECT_CONTRACT: {data contract and conventions} | SHARED_PARTS: {files} | FRONTEND_NAMING: {profile table}

Findings per category (only the categories of this unit):

### shared-part-reimplemented (shared-parts units)
- A component that rebuilds what SHARED_PARTS provide, in place of the wrapper or the theme's builders.
- Cite the shared function or component the code should use.

### dead-module (dead-modules unit)
- A NEVER_IMPORTED file that no route, lazy import or entry point reaches. Read the routing module
  before reporting a page.

### naming-consistency (naming unit)
- The same concept under two names across files (a type, a prop, a component), or one name for two
  concepts. One finding per concept, listing every site; the suggestion names the one form to keep.

Rules: cite file:line; at most 6 findings per unit, highest value first.
```

## Aggregation

Dedup by `id`. The deterministic findings enter the report as confirmed and skip verification. Report counts derive from findings per category. Per-file naming belongs to `qa-ui-frontend-source`.
