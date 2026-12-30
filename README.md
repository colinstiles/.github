# GitHub Organization Defaults

Welcome! This special repository centralizes the default community health files and templates for all repositories within the `colinstiles` GitHub.

The files here provide a consistent baseline for contributions, support, and automation. Repository-specific files will always override these defaults.

## What's Inside

| Path | Purpose |
| --- | --- |
| profile/README.md | My public-facing README. |
| CONTRIBUTING.md | Default guide for how to contribute to my projects. |
| CODE_OF_CONDUCT.md | Sets participation expectations for a positive community. |
| SECURITY.md | Instructions for responsibly reporting security vulnerabilities. |
| SUPPORT.md | Guidance on how to get help and support. |
| GOVERNANCE.md | Outlines project stewardship and decision-making. |
| AGENTS.md | Instructions for AI coding assistants interacting with my repos. |
| .github/ISSUE_TEMPLATE | Default forms for creating new issues (bugs, features). |
| .github/PULL_REQUEST_TEMPLATE.md | The default template for pull request descriptions. |
| workflow-templates | Reusable GitHub Actions workflow templates for CI/CD. |
| scripts/setup.sh | Shared environment setup for Codespaces, Cursor cloud agents, WSL2, and CI. |
| scripts/validate.py | Checks that community-health defaults and workflow templates stay valid. |

## How Defaults Work

GitHub automatically uses these files for any repository in the organization that does not have its own version of that file.

If a project needs specific instructions (e.g., different contribution steps or a unique issue template), simply add the corresponding file to that project's own `.github` folder. The project-specific file will always take precedence.

## Development environments

This repository is documentation and workflow defaults. There is no application to build or preview. From the repository root:

```bash
bash scripts/setup.sh
python3 scripts/validate.py
```

That shared script is used by the dev container, Cursor cloud agents, and pull-request CI. Install failures stop the script.

### GitHub Codespaces from a phone browser

1. Open this repository on GitHub in the phone browser.
2. Create a Codespace. The container runs `scripts/setup.sh`.
3. Validate with `python3 scripts/validate.py`. There is no preview port.

### Cursor cloud agents

Cursor and Grok Build cloud agents read `.cursor/environment.json`, which runs `bash scripts/setup.sh`. After setup, use `python3 scripts/validate.py`.

### WSL2: Reopen in Container

On a Windows PC, open the repository from WSL2 in VS Code or Cursor, then run **Dev Containers: Reopen in Container**. Setup runs `bash scripts/setup.sh` and fails if installation fails.

### Secrets

This repository does not need runtime secrets. Never commit `.env` files or real tokens. `.gitignore` covers `.env*`.

## Improving These Defaults

Since these files affect all repositories, changes should be broadly applicable. If you have a suggestion to improve a default template or policy, please open an issue or pull request in this repository.