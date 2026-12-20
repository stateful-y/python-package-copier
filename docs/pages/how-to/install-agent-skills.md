# How to install the agent skills

This guide shows you how to install the `stateful-y` plugin of shared agent skills in Claude Code and
Codex, and keep it current. The plugin is separate from the template: you can use it in any project.

## Prerequisites

- Claude Code, Codex, or both.
- For the OpenSpec skills, the `openspec` CLI, at the version or later that their `generatedBy`
  field names.

## Steps

### 1. Install in Claude Code

```console
claude plugin marketplace add stateful-y/stateful-y-devkit
claude plugin install stateful-y@stateful-y
```

### 2. Turn on automatic updates in Claude Code

Run `/plugin`, open **Marketplaces**, select `stateful-y`, and select **Enable auto-update**.
Automatic updates are off by default. A new version loads when you run `/reload-plugins` or start
the next session.

To update by hand, run `claude plugin update stateful-y@stateful-y`.

### 3. Install in Codex

```console
codex plugin marketplace add stateful-y/stateful-y-devkit
codex plugin add stateful-y@stateful-y
```

To update by hand, run `codex plugin marketplace upgrade stateful-y`.

### 4. Run a skill

In Claude Code, a plugin skill has the plugin's name as a prefix, for example
`/stateful-y:opsx-explain` or `/stateful-y:qa`. Both agents also pick a skill from its description.

## Offer the plugin in a repository

A project generated from the template already has this file. In any other repository, add this to
`.claude/settings.json`. Claude Code then offers the plugin to each
person who trusts the folder:

```json
{
  "extraKnownMarketplaces": {
    "stateful-y": {
      "source": { "source": "github", "repo": "stateful-y/stateful-y-devkit" }
    }
  },
  "enabledPlugins": { "stateful-y@stateful-y": true }
}
```

## See also

- [Agent skills plugin](../reference/agent-skills-plugin.md)
- [How to change an agent skill](change-an-agent-skill.md)
