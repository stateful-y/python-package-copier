"""Refresh the plugin's OpenSpec skills from the installed OpenSpec CLI.

    python scripts/refresh_openspec_skills.py

The script runs the CLI in a temporary project, with every workflow turned on and a temporary
home folder next to the project, so nothing is written outside the plugin. It copies each
skill folder whole, drops the slash from each skill name in its Markdown files, so that one
text serves both agents, writes the CLI version into each skill's frontmatter, and removes the
generated skills the CLI no longer writes.
"""

import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

PLUGIN_SKILLS = Path(__file__).parent.parent / "plugins" / "stateful-y" / "skills"
WORKFLOWS = [
    "propose",
    "explore",
    "new",
    "continue",
    "apply",
    "update",
    "ff",
    "sync",
    "archive",
    "bulk-archive",
    "verify",
    "onboard",
]
NOTICE = """# Notice

This skill is generated from [OpenSpec](https://github.com/Fission-AI/OpenSpec), version
`{version}`, under the MIT license. Copyright belongs to its authors.
The license text is in `licenses/OpenSpec.txt` of this plugin.

`scripts/refresh_openspec_skills.py` writes this folder, so do not edit it by hand. The script
drops the slash from each skill name, so that one text serves both agents, and writes the
version into the frontmatter.
"""
_SLASH_NAME = re.compile(r"(?<![\w./-])/(openspec-[a-z-]+)")
_FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
_GENERATED_BY = re.compile(r'^\s+generatedBy: "[^"]+"$', re.MULTILINE)


def drop_slash_from_skill_names(text):
    """Write each skill name bare, because each agent starts a skill in its own way."""
    return _SLASH_NAME.sub(r"\1", text)


def add_generated_by(text, version):
    """Add `generatedBy` as the last line of the frontmatter's `metadata` block."""
    match = _FRONTMATTER.match(text)
    lines = match.group(1).splitlines()
    if "metadata:" not in lines:
        lines.append("metadata:")
    end = lines.index("metadata:") + 1
    while end < len(lines) and lines[end].startswith("  "):
        end += 1
    lines.insert(end, f'  generatedBy: "{version}"')
    return "---\n" + "\n".join(lines) + "\n---\n" + text[match.end() :]


def is_generated(skill):
    """Whether the script wrote this plugin skill, judged from its frontmatter only."""
    match = _FRONTMATTER.match((skill / "SKILL.md").read_text(encoding="utf-8"))
    return bool(match and _GENERATED_BY.search(match.group(1)))


def refuse_to_replace_hand_written_skills(plugin_skills, names):
    """Raise when the CLI writes a skill whose name a hand-written plugin skill already has."""
    taken = [
        name
        for name in names
        if (plugin_skills / name).exists()
        and not ((plugin_skills / name / "SKILL.md").is_file() and is_generated(plugin_skills / name))
    ]
    if taken:
        raise ValueError(f"These skills are written by hand, so nothing is changed: {', '.join(taken)}.")


def remove_stale_skills(plugin_skills, names):
    """Remove each generated plugin skill whose name the CLI no longer writes."""
    if not names:
        raise ValueError("The CLI wrote no skill, so no generated skill is removed.")
    for skill in sorted(plugin_skills.iterdir()):
        if skill.name not in names and (skill / "SKILL.md").is_file() and is_generated(skill):
            shutil.rmtree(skill)


def generate_skills(folder):
    """Run the CLI in a sealed temporary project and return its version and skills folder."""
    home, project = folder / "home", folder / "project"
    (home / ".config" / "openspec").mkdir(parents=True)
    project.mkdir()
    config = {"profile": "custom", "workflows": WORKFLOWS}
    (home / ".config" / "openspec" / "config.json").write_text(json.dumps(config), encoding="utf-8", newline="\n")
    # A config folder set for an agent points at the real one, whatever HOME says.
    inherited = {key: value for key, value in os.environ.items() if key not in {"CLAUDE_CONFIG_DIR", "CODEX_HOME"}}
    env = {
        **inherited,
        "HOME": str(home),
        "XDG_CONFIG_HOME": str(home / ".config"),
        "XDG_DATA_HOME": str(home / ".local" / "share"),
        "OPENSPEC_TELEMETRY": "0",
    }

    # On Windows the CLI is a .cmd file, which starts only from its full path.
    cli = shutil.which("openspec")
    if cli is None:
        raise FileNotFoundError("The openspec CLI is not on PATH.")

    def run(*args):
        return subprocess.run(
            [cli, *args],
            cwd=project,
            env=env,
            stdin=subprocess.DEVNULL,
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
        ).stdout

    version = run("--version").strip()
    run("init", "--scope", "project", "--tools", "claude", "--no-animation")
    return version, project / ".agents" / "skills"


def main():
    with tempfile.TemporaryDirectory() as folder:
        version, generated = generate_skills(Path(folder))
        names = sorted(path.parent.name for path in generated.glob("*/SKILL.md"))
        refuse_to_replace_hand_written_skills(PLUGIN_SKILLS, names)
        remove_stale_skills(PLUGIN_SKILLS, names)
        for name in names:
            target = PLUGIN_SKILLS / name
            shutil.rmtree(target, ignore_errors=True)
            shutil.copytree(generated / name, target)
            for path in sorted(target.rglob("*.md")):
                path.write_text(
                    drop_slash_from_skill_names(path.read_text(encoding="utf-8")), encoding="utf-8", newline="\n"
                )
            (target / "SKILL.md").write_text(
                add_generated_by((target / "SKILL.md").read_text(encoding="utf-8"), version),
                encoding="utf-8",
                newline="\n",
            )
            (target / "NOTICE.md").write_text(NOTICE.format(version=version), encoding="utf-8", newline="\n")
    print(f"Refreshed {len(names)} skills from OpenSpec {version}.")


if __name__ == "__main__":
    main()
