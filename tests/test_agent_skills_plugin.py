"""The shared agent skills plugin: catalogs, skill text and the QA manifest."""

import importlib.util
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).parent.parent
PLUGIN = ROOT / "plugins" / "stateful-y"
SKILLS = sorted(path.parent for path in (PLUGIN / "skills").glob("*/SKILL.md"))
MANIFEST = PLUGIN / "skills" / "qa" / "scripts" / "qa_manifest.py"
_REFRESH_SPEC = importlib.util.spec_from_file_location("refresh", ROOT / "scripts" / "refresh_openspec_skills.py")
REFRESH = importlib.util.module_from_spec(_REFRESH_SPEC)
_REFRESH_SPEC.loader.exec_module(REFRESH)
GENERATED_SKILLS = [skill for skill in SKILLS if REFRESH.is_generated(skill)]
_REVIEW_SPEC = importlib.util.spec_from_file_location(
    "review_manifest", PLUGIN / "skills" / "opsx-review" / "scripts" / "review_manifest.py"
)
REVIEW_MANIFEST = importlib.util.module_from_spec(_REVIEW_SPEC)
_REVIEW_SPEC.loader.exec_module(REVIEW_MANIFEST)

# Paths into one person's machine or the old home of a skill. `.claude/commands` alone
# stays allowed, because the QA family audits that folder in each project.
BANNED_TEXT = ["~/.claude", "${CLAUDE", ".claude/commands/qa", "/home/", "$HOME", "~/.agents", "/opsx:"]
# A macOS home folder, or a Windows path, with its backslash escaped (as in JSON) or not.
BANNED_PATTERN = re.compile(r"/Users/|(?<![A-Za-z])[A-Za-z]:\\{1,2}[A-Za-z]{2}")
# Rules for one repository belong in its project profile. python-package-copier is not
# listed, because `write-shared-skill` has to name the repository that holds the plugin and
# `qa-assets` has to name the template that writes skill copies.
BANNED_IN_SKILLS = [
    "yohou",
    "kedro-dagster",
    "kedro-azureml-pipeline",
    "sklearn-optuna",
    "sklearn-wrap",
]
SIBLING_FILE = re.compile(r"(?:\.\.|\{skills\})/([a-z0-9-]+)/((?:SKILL\.md|(?:references|assets|scripts)/[\w.-]+))")
BUNDLED_FILE = re.compile(r"(?<![\w./}-])((?:references|assets|scripts)/[\w-]+\.\w+)")


def _frontmatter(skill):
    text = (skill / "SKILL.md").read_text(encoding="utf-8")
    match = re.match(r"---\n(.*?)\n---\n", text, re.DOTALL)
    assert match, f"{skill.name} has no frontmatter"
    # Invalid YAML raises here, as it does in an agent that then drops the skill.
    return yaml.safe_load(match.group(1))


def _skill_ids():
    return [skill.name for skill in SKILLS]


def test_the_plugin_has_skills():
    assert SKILLS


def test_both_catalogs_name_the_same_plugin_and_folder():
    claude = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    codex = json.loads((ROOT / ".agents" / "plugins" / "marketplace.json").read_text(encoding="utf-8"))
    manifest = json.loads((PLUGIN / "plugin.json").read_text(encoding="utf-8"))

    assert claude["name"] == codex["name"]
    assert [entry["name"] for entry in claude["plugins"]] == [manifest["name"]]
    assert [entry["name"] for entry in codex["plugins"]] == [manifest["name"]]
    assert claude["plugins"][0]["source"] == codex["plugins"][0]["source"]["path"] == "./plugins/stateful-y"


def test_no_version_pins_the_plugin():
    # Claude Code reads a version from either file and then stops delivering new commits.
    assert "version" not in json.loads((PLUGIN / "plugin.json").read_text(encoding="utf-8"))
    catalog = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    assert all("version" not in entry for entry in catalog["plugins"])


@pytest.mark.parametrize("skill", SKILLS, ids=_skill_ids())
def test_skill_name_matches_its_folder_and_it_has_a_description(skill):
    frontmatter = _frontmatter(skill)
    assert frontmatter["name"] == skill.name
    assert isinstance(frontmatter["description"], str) and frontmatter["description"].strip()


@pytest.mark.parametrize("line", ['description: "unterminated', "description: Use it: now", "description: >x"])
def test_invalid_frontmatter_fails(tmp_path, line):
    skill = _write_skill(tmp_path / "skill", f"---\nname: skill\n{line}\n---\n")

    with pytest.raises(yaml.YAMLError):
        _frontmatter(skill)


@pytest.mark.parametrize("skill", SKILLS, ids=_skill_ids())
def test_every_file_a_skill_names_exists(skill):
    text = (skill / "SKILL.md").read_text(encoding="utf-8")
    for sibling, name in SIBLING_FILE.findall(text):
        assert (skill.parent / sibling / name).is_file(), f"{skill.name} names {sibling}/{name}"
    for name in BUNDLED_FILE.findall(text):
        assert (skill / name).is_file(), f"{skill.name} names {name}"


PLUGIN_FILES = sorted(p for p in PLUGIN.rglob("*") if p.is_file() and "__pycache__" not in p.parts)


@pytest.mark.parametrize("path", PLUGIN_FILES, ids=lambda p: p.name)
def test_no_plugin_file_names_a_machine_path(path):
    text = path.read_text(encoding="utf-8")
    assert [banned for banned in BANNED_TEXT if banned in text] + BANNED_PATTERN.findall(text) == []


@pytest.mark.parametrize(
    ("text", "banned"),
    [
        ("/Users/ana/x.py", True),
        (r"C:\Users\ana", True),
        (r"C:\\Users\\ana", True),
        (r"c:\Users\ana", True),
        (r"print('FOO:\n')", False),
        (r"print('x:\n')", False),
        ("GET /users/1", False),
    ],
)
def test_the_machine_path_pattern(text, banned):
    assert bool(BANNED_PATTERN.search(text)) is banned


@pytest.mark.parametrize("skill", SKILLS, ids=_skill_ids())
def test_no_skill_names_a_repository(skill):
    text = (skill / "SKILL.md").read_text(encoding="utf-8")
    assert [banned for banned in BANNED_IN_SKILLS if banned in text] == []


HAND_WRITTEN_SKILLS = [skill for skill in SKILLS if skill not in GENERATED_SKILLS]
DASH = re.compile("[–—]")


@pytest.mark.parametrize("skill", HAND_WRITTEN_SKILLS, ids=lambda skill: skill.name)
def test_no_hand_written_skill_file_holds_a_dash(skill):
    files = sorted(p for p in skill.rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    with_dash = [str(p.relative_to(ROOT)) for p in files if DASH.search(p.read_text(encoding="utf-8"))]
    assert with_dash == [], f"em or en dash in {with_dash}"


QA_SPOKES = [skill for skill in SKILLS if skill.name.startswith("qa-") and skill.name != "qa-ui"]


@pytest.mark.parametrize("skill", QA_SPOKES, ids=lambda skill: skill.name)
def test_a_qa_spoke_starts_only_on_an_explicit_qa_request(skill):
    # A spoke starts many agents, so "review my tests" must not select it.
    description = _frontmatter(skill)["description"]
    assert "multi-agent" in description[:40]
    assert f"Use when the request contains the word QA or names {skill.name}." in description
    assert "Do not use for any other request" in description


def test_qa_assets_expects_every_skill_the_template_copies_into_a_project():
    template = {path.parent.name for path in (ROOT / "template" / ".claude" / "skills").glob("*/SKILL.md")}
    copies = template & {skill.name for skill in SKILLS}
    text = (PLUGIN / "skills" / "qa-assets" / "SKILL.md").read_text(encoding="utf-8")

    assert copies
    assert {name for name in copies if f"`{name}`" not in text} == set()


def test_the_reference_page_lists_every_section_of_the_project_profile():
    hub = (PLUGIN / "skills" / "qa" / "SKILL.md").read_text(encoding="utf-8")
    page = (ROOT / "docs" / "pages" / "reference" / "agent-skills-plugin.md").read_text(encoding="utf-8")
    template = re.search(r"```markdown\n# QA profile\n(.*?)\n```", hub, re.DOTALL).group(1)
    table = page.split("| Section | Read by | Holds |\n| --- | --- | --- |\n")[1].split("\n\n")[0]

    assert [row.split("|")[1].strip() for row in table.splitlines()] == re.findall(r"^## (.+)$", template, re.M)


EVAL_FILES = sorted((PLUGIN / "skills").glob("*/evals/evals.json"))


@pytest.mark.parametrize("path", EVAL_FILES, ids=lambda path: path.parent.parent.name)
def test_every_eval_file_is_valid(path):
    skill = path.parent.parent
    try:
        evals = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        pytest.fail(f"{skill.name}: evals.json is not valid JSON: {error}")
    assert evals.get("skill_name") == skill.name, f"{skill.name}: skill_name is {evals.get('skill_name')!r}"
    assert evals.get("evals"), f"{skill.name}: no eval entries"
    for entry in evals["evals"]:
        label = f"{skill.name} eval {entry.get('id')}"
        assert isinstance(entry.get("prompt"), str) and entry["prompt"].strip(), f"{label}: no prompt"
        assert isinstance(entry.get("expected_output"), str) and entry["expected_output"].strip(), (
            f"{label}: no expected_output"
        )
        expectations = entry.get("expectations")
        assert isinstance(expectations, list) and expectations, f"{label}: no expectations"
        assert all(isinstance(text, str) and text.strip() for text in expectations), f"{label}: empty expectation"
        missing = [name for name in entry.get("files", []) if not (skill / name).is_file()]
        assert missing == [], f"{label}: missing files {missing}"


def test_every_notice_names_a_license_file_that_ships_with_the_plugin():
    notices = sorted((PLUGIN / "skills").glob("*/NOTICE.md"))
    assert notices
    for notice in notices:
        named = re.findall(r"`(licenses/[\w.-]+)`", notice.read_text(encoding="utf-8"))
        assert len(named) == 1, f"{notice.parent.name} names {named}"
        assert (PLUGIN / named[0]).is_file(), f"{notice.parent.name} names {named[0]}"


def test_the_openspec_skills_come_from_one_cli_version():
    assert len(GENERATED_SKILLS) == 13
    assert len({_frontmatter(skill)["metadata"]["generatedBy"] for skill in GENERATED_SKILLS}) == 1
    assert all((skill / "NOTICE.md").is_file() for skill in GENERATED_SKILLS)


def test_generated_openspec_text_names_skills_without_a_slash():
    text = "Run `/openspec-apply-change add-auth`, from .claude/skills/openspec-explore."

    assert REFRESH.drop_slash_from_skill_names(text) == (
        "Run `openspec-apply-change add-auth`, from .claude/skills/openspec-explore."
    )


def test_no_committed_openspec_file_names_a_skill_with_a_slash():
    files = sorted(path for skill in GENERATED_SKILLS for path in skill.rglob("*.md"))
    with_slash = [
        str(path.relative_to(ROOT))
        for path in files
        if REFRESH.drop_slash_from_skill_names(path.read_text(encoding="utf-8")) != path.read_text(encoding="utf-8")
    ]

    assert with_slash == []


@pytest.mark.parametrize(
    ("frontmatter", "expected"),
    [
        (
            "name: x\nmetadata:\n  author: a\n  tags:\n    - b\nlicense: MIT",
            'name: x\nmetadata:\n  author: a\n  tags:\n    - b\n  generatedBy: "2.4.1"\nlicense: MIT',
        ),
        ("name: x", 'name: x\nmetadata:\n  generatedBy: "2.4.1"'),
    ],
    ids=["after-the-metadata-block", "new-metadata-block"],
)
def test_the_version_goes_into_the_metadata_block(frontmatter, expected):
    text = f"---\n{frontmatter}\n---\nBody.\n"

    assert REFRESH.add_generated_by(text, "2.4.1") == f"---\n{expected}\n---\nBody.\n"


def _write_skill(folder, text):
    folder.mkdir(parents=True)
    (folder / "SKILL.md").write_text(text, encoding="utf-8")
    return folder


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ('---\nname: x\nmetadata:\n  generatedBy: "2.4.1"\n---\n', True),
        ('---\nname: x\n---\nThe CLI writes generatedBy: "2.4.1".\n', False),
        ('No frontmatter.\n  generatedBy: "2.4.1"\n', False),
    ],
    ids=["in-frontmatter", "in-body", "no-frontmatter"],
)
def test_a_skill_is_generated_only_by_its_frontmatter(tmp_path, text, expected):
    assert REFRESH.is_generated(_write_skill(tmp_path / "skill", text)) is expected


def test_the_refresh_removes_only_stale_generated_skills(tmp_path):
    generated = '---\nname: x\nmetadata:\n  generatedBy: "2.4.1"\n---\n'
    kept = _write_skill(tmp_path / "openspec-kept", generated)
    stale = _write_skill(tmp_path / "openspec-stale", generated)
    hand_written = _write_skill(tmp_path / "decide", "---\nname: decide\n---\n")

    REFRESH.remove_stale_skills(tmp_path, ["openspec-kept"])

    assert kept.is_dir() and hand_written.is_dir() and not stale.exists()


def test_the_refresh_removes_nothing_when_the_cli_writes_no_skill(tmp_path):
    skill = _write_skill(tmp_path / "openspec-kept", '---\nname: x\nmetadata:\n  generatedBy: "2.4.1"\n---\n')

    with pytest.raises(ValueError, match="no skill"):
        REFRESH.remove_stale_skills(tmp_path, [])

    assert skill.is_dir()


GENERATED_TEXT = '---\nname: x\nmetadata:\n  generatedBy: "1.0.0"\n---\n'


def _refresh_into(tmp_path, monkeypatch, cli_skills):
    """Run the refresh on a plugin folder in tmp_path, with a stand-in for the CLI's output."""
    plugin = tmp_path / "plugin"
    plugin.mkdir(exist_ok=True)

    def generate(folder):
        for name in cli_skills:
            skill = _write_skill(folder / "out" / name, f"---\nname: {name}\n---\nThen run /openspec-explore.\n")
            (skill / "references").mkdir()
            (skill / "references" / "more.md").write_text("See /openspec-explore.\n", encoding="utf-8")
        return "9.9.9", folder / "out"

    monkeypatch.setattr(REFRESH, "PLUGIN_SKILLS", plugin)
    monkeypatch.setattr(REFRESH, "generate_skills", generate)
    REFRESH.main()
    return plugin


def test_the_refresh_writes_each_skill_whole(tmp_path, monkeypatch):
    old = _write_skill(tmp_path / "plugin" / "openspec-explore", GENERATED_TEXT)
    (old / "left-over.md").write_text("old\n", encoding="utf-8")

    plugin = _refresh_into(tmp_path, monkeypatch, ["openspec-explore"])

    skill = plugin / "openspec-explore"
    assert _frontmatter(skill) == {"name": "openspec-explore", "metadata": {"generatedBy": "9.9.9"}}
    assert (skill / "SKILL.md").read_text(encoding="utf-8").endswith("Then run openspec-explore.\n")
    assert (skill / "references" / "more.md").read_text(encoding="utf-8") == "See openspec-explore.\n"
    assert "version\n`9.9.9`" in (skill / "NOTICE.md").read_text(encoding="utf-8")
    assert not (skill / "left-over.md").exists()


def test_the_refresh_keeps_a_hand_written_skill_with_the_same_name(tmp_path, monkeypatch):
    stale = _write_skill(tmp_path / "plugin" / "openspec-stale", GENERATED_TEXT)
    mine = _write_skill(tmp_path / "plugin" / "openspec-new", "---\nname: openspec-new\n---\nMine.\n")

    with pytest.raises(ValueError, match="written by hand.*openspec-new"):
        _refresh_into(tmp_path, monkeypatch, ["openspec-explore", "openspec-new"])

    assert (mine / "SKILL.md").read_text(encoding="utf-8").endswith("Mine.\n")
    assert stale.is_dir() and not (tmp_path / "plugin" / "openspec-explore").exists()


def test_the_refresh_runs_the_cli_away_from_the_real_config(tmp_path, monkeypatch):
    calls = []

    def run(command, **kwargs):
        calls.append((command, kwargs["env"]))
        return subprocess.CompletedProcess(command, 0, stdout="9.9.9\n")

    monkeypatch.setenv("CLAUDE_CONFIG_DIR", "real")
    monkeypatch.setenv("CODEX_HOME", "real")
    monkeypatch.setattr(REFRESH.shutil, "which", lambda name: f"full/path/{name}")
    monkeypatch.setattr(REFRESH.subprocess, "run", run)

    version, _ = REFRESH.generate_skills(tmp_path)

    assert version == "9.9.9"
    assert all(command[0] == "full/path/openspec" for command, _ in calls)
    assert calls[1][0][1:4] == ["init", "--scope", "project"]
    assert all("real" not in env.values() and env["HOME"] == str(tmp_path / "home") for _, env in calls)


def test_the_refresh_says_when_the_cli_is_missing(tmp_path, monkeypatch):
    monkeypatch.setattr(REFRESH.shutil, "which", lambda name: None)

    with pytest.raises(FileNotFoundError, match="openspec CLI is not on PATH"):
        REFRESH.generate_skills(tmp_path)


def test_the_qa_manifest_lists_plugin_and_codex_skills(tmp_path):
    (tmp_path / "pyproject.toml").write_text('[project]\nname = "demo"\n', encoding="utf-8")
    (tmp_path / "src" / "demo").mkdir(parents=True)
    (tmp_path / "src" / "demo" / "__init__.py").write_text("", encoding="utf-8")
    for folder in ("plugins/stateful-y/skills/plugin-skill", ".agents/skills/codex-skill"):
        (tmp_path / folder).mkdir(parents=True)
        (tmp_path / folder / "SKILL.md").write_text("---\nname: x\n---\n", encoding="utf-8")

    result = subprocess.run(
        [sys.executable, str(MANIFEST), "profile"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )

    assert "SKILLS\tplugins/stateful-y/skills: plugin-skill" in result.stdout
    assert "SKILLS\t.agents/skills: codex-skill" in result.stdout


def test_the_qa_manifest_reads_and_prints_utf8_under_another_locale(tmp_path):
    # An ASCII locale stands in for the Windows code page, so this fails on every system.
    (tmp_path / "pyproject.toml").write_text('[project]\nname = "demo"\n', encoding="utf-8")
    (tmp_path / "src" / "demo").mkdir(parents=True)
    (tmp_path / "src" / "demo" / "__init__.py").write_text("", encoding="utf-8")
    (tmp_path / "docs" / "pages").mkdir(parents=True)
    (tmp_path / "docs" / "pages" / "notes.md").write_text("# Notes\n", encoding="utf-8")
    (tmp_path / "mkdocs.yml").write_text("nav:\n  - Diátaxis → Notes: pages/notes.md\n", encoding="utf-8")
    env = {**os.environ, "LC_ALL": "C", "PYTHONUTF8": "0", "PYTHONCOERCECLOCALE": "0"}
    env.pop("PYTHONIOENCODING", None)

    result = subprocess.run(
        [sys.executable, str(MANIFEST), "docs"],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert "Diátaxis → Notes" in result.stdout


def _write_project(root, files):
    for name in ("pyproject.toml", *files):
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text('[project]\nname = "demo"\n' if name == "pyproject.toml" else "", encoding="utf-8")


def _run_test_units(root, *args):
    return subprocess.run(
        [sys.executable, str(MANIFEST), "units", "tests", *args],
        cwd=root,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )


def test_a_path_finds_the_tests_of_a_flat_tests_folder(tmp_path):
    sources = ["src/demo/__init__.py", "src/demo/cli/__init__.py", "src/demo/cli/_parser.py"]
    matching = ["tests/test_cli.py", "tests/test_cli_options.py", "tests/test_parser.py"]
    _write_project(tmp_path, [*sources, *matching, "tests/test_client.py"])

    result = _run_test_units(tmp_path, "--path", "src/demo/cli")

    assert result.returncode == 0, result.stderr
    assert "paired=src/demo/cli\t" in result.stdout
    assert result.stdout.splitlines()[0].split("files=")[1].split(", ") == matching


def test_a_path_prefers_the_matching_tests_subfolder(tmp_path):
    sources = ["src/demo/__init__.py", "src/demo/cli/__init__.py"]
    _write_project(tmp_path, [*sources, "tests/cli/test_run.py", "tests/test_cli.py"])

    result = _run_test_units(tmp_path, "--path", "src/demo/cli")

    assert result.stdout.splitlines()[0].endswith("files=tests/cli/test_run.py")


@pytest.mark.parametrize("path", ["src/demo", "tests"])
def test_a_path_to_a_whole_root_finds_every_test(tmp_path, path):
    _write_project(tmp_path, ["src/demo/__init__.py", "tests/cli/test_run.py", "tests/test_other.py"])

    result = _run_test_units(tmp_path, "--path", path)

    assert "tests/cli/test_run.py" in result.stdout
    assert "tests/test_other.py" in result.stdout


def test_a_path_with_no_test_fails(tmp_path):
    _write_project(tmp_path, ["src/demo/__init__.py", "src/demo/cli/__init__.py", "tests/test_other.py"])

    result = _run_test_units(tmp_path, "--path", "src/demo/cli")

    assert result.returncode == 1
    assert "no test file is paired with src/demo/cli" in result.stderr


FLAT_PROJECT = [
    "src/demo/__init__.py",
    "src/demo/io.py",
    "src/demo/cli/__init__.py",
    "src/demo/cli/parser.py",
    "src/demo/report/__init__.py",
    "tests/test_cli.py",
    "tests/test_parser.py",
    "tests/test_report.py",
    "tests/test_io.py",
]


def _changed_test_files(root, *changed):
    (root / "changed.txt").write_text("\n".join(changed) + "\n", encoding="utf-8")
    result = _run_test_units(root, "--changed", "changed.txt")
    assert result.returncode == 0, result.stderr
    units = [line for line in result.stdout.splitlines() if line.startswith("UNIT")]
    return [name for unit in units for name in unit.split("files=")[1].split(", ")]


def test_a_changed_subpackage_selects_its_tests_in_a_flat_folder(tmp_path):
    _write_project(tmp_path, FLAT_PROJECT)

    assert _changed_test_files(tmp_path, "src/demo/cli/parser.py") == ["tests/test_cli.py", "tests/test_parser.py"]


def test_changes_in_the_root_and_a_subpackage_select_each_test_once(tmp_path):
    _write_project(tmp_path, FLAT_PROJECT)

    files = _changed_test_files(tmp_path, "src/demo/io.py", "src/demo/cli/parser.py")

    assert sorted(files) == sorted(name for name in FLAT_PROJECT if name.startswith("tests/"))


def test_a_change_outside_the_package_selects_no_test(tmp_path):
    _write_project(tmp_path, FLAT_PROJECT)

    assert _changed_test_files(tmp_path, "README.md", "src/demo/cli/notes.md") == []


def _run_manifest(script, root, *args, **kwargs):
    return subprocess.run(
        [sys.executable, str(script), *args],
        cwd=root,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
        **kwargs,
    )


def test_the_profile_works_without_a_package(tmp_path):
    (tmp_path / "CLAUDE.md").write_text("# Rules\n", encoding="utf-8")

    profile = _run_manifest(MANIFEST, tmp_path, "profile")
    units = _run_manifest(MANIFEST, tmp_path, "units", "source")

    assert profile.returncode == 0, profile.stderr
    assert "PACKAGE\tnone" in profile.stdout and "CLAUDE.md=yes" in profile.stdout
    assert "pass --package or --source-root" in profile.stdout
    assert units.returncode == 1 and "no Python package found" in units.stderr


def test_the_profile_still_fails_when_it_cannot_choose_a_package(tmp_path):
    _write_project(tmp_path, ["src/one/__init__.py", "src/two/__init__.py"])

    result = _run_manifest(MANIFEST, tmp_path, "profile")

    assert result.returncode == 1 and "candidates: one, two" in result.stderr


@pytest.mark.parametrize(
    ("title", "quadrant"),
    [
        ("Tutorials", "Tutorials"),
        ("Getting Started", "Tutorials"),
        ("Learn", "Tutorials"),
        ("1. Learn", "Tutorials"),
        ("01-learn", "Tutorials"),
        ("how-to", "How-to Guides"),
        ("howtoguides", "How-to Guides"),
        ("userguide", "How-to Guides"),
        ("User Guide", "How-to Guides"),
        ("Core concepts", "Explanation"),
        ("API Reference", "Reference"),
        ("api", "Reference"),
        ("apidocs", "Reference"),
        ("Capital costs", None),
        ("Rapid response", None),
        ("Designers", None),
        ("Use scikit-learn", None),
    ],
)
def test_a_quadrant_matches_whole_words(title, quadrant):
    spec = importlib.util.spec_from_file_location("qa_manifest", MANIFEST)
    manifest = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(manifest)

    assert manifest.classify(title, None) == quadrant


def _write_change(root):
    change = root / "openspec" / "changes" / "add-x"
    (change / "specs" / "empty").mkdir(parents=True)
    (change / "proposal.md").write_text(
        "## What Changes\n\n- Add x.\n\n## Capabilities\n\n### New Capabilities\n\n- `empty`: x.\n", encoding="utf-8"
    )
    (change / "tasks.md").write_text("- [x] 1.1 Add x\n", encoding="utf-8")


def test_a_delta_folder_without_a_spec_is_a_finding(tmp_path):
    _write_change(tmp_path)

    assert REVIEW_MANIFEST.check_modified(tmp_path, "add-x")["findings"] == []
    findings = REVIEW_MANIFEST.check_traceability(tmp_path, "add-x")["findings"]
    assert [(f["severity"], f["id"].rsplit(":", 1)[1]) for f in findings if "empty" in f["claim"]] == [
        ("high", "capability-empty-no-delta")
    ]


def test_the_change_review_says_when_the_openspec_cli_is_missing(tmp_path):
    _write_change(tmp_path)
    script = PLUGIN / "skills" / "opsx-review" / "scripts" / "review_manifest.py"
    env = {**os.environ, "PATH": str(tmp_path)}

    everything = _run_manifest(script, tmp_path, "all", "add-x", env=env)
    lifecycle = _run_manifest(script, tmp_path, "lifecycle", "add-x", env=env)

    assert everything.returncode == 1
    assert everything.stderr.startswith("ERROR: the openspec CLI is not on PATH")
    assert json.loads(lifecycle.stdout)["mode"] == "archive-time"


@pytest.mark.parametrize(
    "line",
    [
        "- Address the old layout in src/ghost.py",
        "- Keep the additional checks of src/ghost.py",
        "- Authorize the call in src/ghost.py",
        "- `add-client-retries` changes src/ghost.py",
        "- Change src/new/add.py",
    ],
)
def test_a_line_that_creates_nothing_introduces_no_path(line):
    assert REVIEW_MANIFEST.introduced_paths(line) == set()


@pytest.mark.parametrize(
    "line",
    [
        "- [ ] 1.1 Add `src/fresh.py`",
        "- [ ] 1.1 Create src/fresh.py",
        "- New module: `src/fresh.py`",
        "- The page is written to src/fresh.py",
    ],
)
def test_a_line_that_creates_a_file_introduces_its_path(line):
    assert REVIEW_MANIFEST.introduced_paths(line) == {"src/fresh.py"}


def test_the_change_review_reads_a_task_s_wrapped_lines():
    tasks_md = (
        "## 1. Docs\n\n"
        "- [ ] 1.1 Update the reference page and the how-to page that\n"
        "  describe the walkthrough: `docs/pages/reference/walkthrough-page.md`\n"
        "- [x] 1.2 Run the docs build\n\n"
        "Notes below the list.\n"
    )

    tasks = REVIEW_MANIFEST.parse_tasks(tasks_md)
    blob = REVIEW_MANIFEST.normalize(" ".join(task["text"] for task in tasks))

    assert [task["id"] for task in tasks] == ["1.1", "1.2"]
    assert tasks[0]["text"].endswith("`docs/pages/reference/walkthrough-page.md`")
    assert tasks[1]["text"] == "Run the docs build"
    assert REVIEW_MANIFEST.referenced_in_text("docs/pages/reference/walkthrough-page.md", blob)
