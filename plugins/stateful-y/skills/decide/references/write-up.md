# Write-up templates

`decide` writes three kinds of text: the triage list, the write-up of one point, and the
summary. Each has one fixed shape, so the user always finds the same labels in the same place.
Text in angle brackets is filled in. Everything else is written as shown.

## Format rules

- Use ASCII characters only. Other characters, such as box lines or a typographic minus,
  display differently from one terminal to the next.
- Give every option a Pros line and a Cons line.
- Name exactly one letter in the recommendation.
- End the message with the reply line, so the question is the last thing on screen.

## Triage list

```text
I found <N> decision points in <source>:

1. <short title>
2. <short title>

Reply with all, the numbers to walk through, or none.
```

`<source>` names where the points come from, such as "the design of change add-auth".

## Point

```text
### Point <n> of <N>: <title>

Status: <open | open (unchanged) | revised (<what changed>)>
Decided so far: <none | <n> = <letter>, <n> = <letter>, ...>

**What is decided:** <the choice in one or two sentences, in plain words>

**Why it matters:** <what each choice changes, for whom, and when>

**Options**

- **A. <option name>:** <what it means in practice>
  - Pros: <...>
  - Cons: <...>
- **B. <option name>:** <what it means in practice>
  - Pros: <...>
  - Cons: <...>

**Recommendation:** <letter>, because <the reason, tied to what the user said or the project needs>.

Reply with <A or B | A, B or C | ...>, or describe your own option.
```

Status values:

| Status | When |
| --- | --- |
| `open` | The point is shown for the first time. |
| `open (unchanged)` | The point is shown again, and its options and recommendation are the same. |
| `revised (<what changed>)` | An option, a pro, a con or the recommendation changed. Name the change, such as "revised (option C added)". |

`Decided so far` lists the points answered in this walkthrough, by number and letter. A point
the user skipped is left out.

## Summary

```text
Decisions:

1. <title>: <letter> (<option name>)
2. <title>: skipped
3. <title>: <the user's own option, in one line>
```
