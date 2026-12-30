#!/usr/bin/env python3
"""Validate community-health defaults and workflow templates.

Failures exit non-zero so CI reports broken defaults instead of skipping them.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]

REQUIRED_FILES = [
    "README.md",
    "AGENTS.md",
    "CONTRIBUTING.md",
    "CODE_OF_CONDUCT.md",
    "SECURITY.md",
    "SUPPORT.md",
    "GOVERNANCE.md",
    ".gitignore",
    ".gitattributes",
    ".cursor/BUGBOT.md",
    ".cursor/environment.json",
    ".devcontainer/devcontainer.json",
    ".github/dependabot.yml",
    ".github/workflows/ci.yml",
    "scripts/setup.sh",
    "scripts/validate.py",
    "workflow-templates/python-ci.yml",
    "workflow-templates/python-ci.properties.json",
    "workflow-templates/python.svg",
    "workflow-templates/node-ci.yml",
    "workflow-templates/node-ci.properties.json",
    "workflow-templates/node.svg",
]


def fail(message: str) -> None:
    print(message, file=sys.stderr)
    raise SystemExit(1)


def load_yaml(path: Path):
    try:
        with path.open(encoding="utf-8") as handle:
            return yaml.safe_load(handle)
    except yaml.YAMLError as exc:
        fail(f"{path.relative_to(ROOT)} is not valid YAML: {exc}")


def load_json(path: Path):
    try:
        with path.open(encoding="utf-8") as handle:
            return json.load(handle)
    except json.JSONDecodeError as exc:
        fail(f"{path.relative_to(ROOT)} is not valid JSON: {exc}")


def check_required_files() -> None:
    missing = [name for name in REQUIRED_FILES if not (ROOT / name).is_file()]
    if missing:
        fail("Missing required files:\n- " + "\n- ".join(missing))


def check_no_committed_env_files() -> None:
    leaked = []
    for path in ROOT.rglob(".env*"):
        if ".git" in path.parts:
            continue
        if path.name == ".env.example":
            continue
        leaked.append(str(path.relative_to(ROOT)))
    if leaked:
        fail("Committed environment files are not allowed:\n- " + "\n- ".join(leaked))


def check_gitignore() -> None:
    text = (ROOT / ".gitignore").read_text(encoding="utf-8")
    if ".env*" not in text:
        fail(".gitignore must cover .env*")


def check_gitattributes() -> None:
    text = (ROOT / ".gitattributes").read_text(encoding="utf-8")
    if "eol=lf" not in text:
        fail(".gitattributes must keep text files on LF line endings")


def check_json_files() -> None:
    for path in [
        ROOT / ".cursor/environment.json",
        ROOT / ".devcontainer/devcontainer.json",
        ROOT / "workflow-templates/python-ci.properties.json",
        ROOT / "workflow-templates/node-ci.properties.json",
    ]:
        data = load_json(path)
        if not isinstance(data, dict):
            fail(f"{path.relative_to(ROOT)} must contain a JSON object")


def check_dependabot() -> None:
    data = load_yaml(ROOT / ".github/dependabot.yml")
    if not isinstance(data, dict) or data.get("version") != 2:
        fail(".github/dependabot.yml must be Dependabot version 2")
    ecosystems = {
        update.get("package-ecosystem")
        for update in data.get("updates", [])
        if isinstance(update, dict)
    }
    if "github-actions" not in ecosystems:
        fail(".github/dependabot.yml must update the github-actions ecosystem")


def check_ci_workflow() -> None:
    data = load_yaml(ROOT / ".github/workflows/ci.yml")
    if not isinstance(data, dict):
        fail(".github/workflows/ci.yml must contain a mapping")
    jobs = data.get("jobs")
    if not isinstance(jobs, dict) or not jobs:
        fail(".github/workflows/ci.yml must define at least one job")
    text = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
    if "scripts/setup.sh" not in text:
        fail("CI must run scripts/setup.sh")
    if "scripts/validate.py" not in text:
        fail("CI must run scripts/validate.py")


def check_workflow_template(stem: str, required_snippets: list[str], forbidden_snippets: list[str]) -> None:
    workflow_path = ROOT / f"workflow-templates/{stem}.yml"
    metadata_path = ROOT / f"workflow-templates/{stem}.properties.json"
    workflow = load_yaml(workflow_path)
    metadata = load_json(metadata_path)

    if not isinstance(workflow, dict):
        fail(f"{workflow_path.relative_to(ROOT)} must contain a mapping")
    if "jobs" not in workflow:
        fail(f"{workflow_path.relative_to(ROOT)} must define jobs")
    if not isinstance(metadata, dict):
        fail(f"{metadata_path.relative_to(ROOT)} must contain a JSON object")
    for key in ("name", "description"):
        if not metadata.get(key):
            fail(f"{metadata_path.relative_to(ROOT)} must include {key}")

    icon_name = metadata.get("iconName")
    if icon_name and not str(icon_name).startswith("octicon "):
        icon_path = ROOT / f"workflow-templates/{icon_name}.svg"
        if not icon_path.is_file():
            fail(f"{metadata_path.relative_to(ROOT)} references missing icon {icon_name}.svg")

    text = workflow_path.read_text(encoding="utf-8")
    for snippet in required_snippets:
        if snippet not in text:
            fail(f"{workflow_path.relative_to(ROOT)} must include {snippet!r}")
    for snippet in forbidden_snippets:
        if snippet in text:
            fail(f"{workflow_path.relative_to(ROOT)} must not include {snippet!r}")


def main() -> None:
    check_required_files()
    check_no_committed_env_files()
    check_gitignore()
    check_gitattributes()
    check_json_files()
    check_dependabot()
    check_ci_workflow()
    check_workflow_template(
        "python-ci",
        required_snippets=[
            "3.13",
            "uv sync --locked",
            "ruff check",
            "pytest",
            "astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951",
        ],
        forbidden_snippets=["3.9", "|| true", "--exit-zero", "setup-uv@v10"],
    )
    check_workflow_template(
        "node-ci",
        required_snippets=["26.15.1", "npm ci"],
        forbidden_snippets=["lts/*", "npm install"],
    )
    print("Validation passed")


if __name__ == "__main__":
    main()
