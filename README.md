# Smartango Governance Workflows

Public reusable GitHub Actions (`workflow_call`) entrypoints for **Smartango AI Engineering Governance**.

This repository exposes thin, standardized workflow interfaces that connect authorized client repositories to Smartango's private governance engine—enforcing specification alignment, atomic task execution, Conventional Commit validation, and automated changelog generation without polluting application codebases with orchestration scripts.

---

## Available Reusable Workflows

| Workflow | Trigger | Purpose |
| :--- | :--- | :--- |
| `.github/workflows/orchestrate-planning.yml` | `workflow_call` | Injects deterministic gap-analysis and atomic backlog planning guidelines into an unassigned `planning` issue. |
| `.github/workflows/orchestrate-execution.yml` | `workflow_call` | Extracts the next pending `[ ] TASK-XXX` from `BACKLOG.md` and emits a scoped, unassigned `coding` issue. |
| `.github/workflows/pr-guardrails.yml` | `workflow_call` | Validates Conventional Commit PR titles, enforces documentation/code scope boundaries, and updates `CHANGELOG.md` in-PR for Squash & Merge workflows. |

---

## Activation & Onboarding

Access to the underlying governance prompts and parsing engine requires an active **Smartango Governance** subscription and repository authorization:

1. **Install the GitHub App:** Install the **[Smartango Governance Engine](https://github.com/apps/smartango-governance-engine)** GitHub App on the target repository (`owner/repo`).
2. **Account Activation:** Once your repository registration is approved by Smartango, automated provisioning configures the required repository secret (`GOVERNANCE_ENGINE_SSH_KEY`), standard labels (`spec`, `planning`, `coding`), and opens a Pull Request with minimal caller workflows.
3. **Merge & Run:** Merge the onboarding Pull Request to enable automated PR guardrails and on-demand planning/execution dispatch.

---

## Caller Workflow Example

Authorized repositories invoke these workflows via minimal caller files under `.github/workflows/`:

```yaml
name: PR Guardrails

on:
  pull_request:
    types: [opened, reopened, edited, synchronize]

jobs:
  guardrails:
    uses: smartango/governance-workflows/.github/workflows/pr-guardrails.yml@main
    secrets:
      GOVERNANCE_ENGINE_SSH_KEY: ${{ secrets.GOVERNANCE_ENGINE_SSH_KEY }}
```

---

## License & Terms

The workflow wrappers in this repository are provided for integration with authorized **Smartango** commercial services. The underlying governance engine, prompt architectures, and orchestration tooling remain the exclusive proprietary property of **Daniele Cruciani / Smartango**.

