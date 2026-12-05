# Smartango Governance Workflows

Public reusable GitHub Actions (`workflow_call`) entrypoints for **Smartango AI Engineering Governance**.

This repository exposes thin, standardized workflow interfaces that connect authorized client repositories to Smartango's private governance engine—enforcing specification alignment, atomic task execution, Conventional Commit validation, and automated SemVer releases without polluting application codebases with orchestration scripts.

---

## How Your Workflow Changes

Instead of letting AI agents generate sprawling, unreviewed multi-file changes, development follows a deterministic three-phase loop with explicit human approval gates:

```mermaid
flowchart LR
    subgraph Gate1["1. Spec-Only (Human + AI)"]
        S1["Update spec.md only"] --> S2["Review & Merge PR"]
    end

    subgraph Gate2["2. Plan-Atomic (AI -> Human)"]
        P1["Gap analysis: spec.md vs src/"] --> P2["Generate 3–5 atomic tasks in BACKLOG.md"]
        P2 --> P3["Review & Merge BACKLOG.md"]
    end

    subgraph Gate3["3. Implement-Atomic (Loop)"]
        E1["Emit 1 unassigned 'coding' issue"] --> E2["Assign to Copilot / AI Agent"]
        E2 --> E3["Atomic PR + CI Guardrails"]
        E3 --> E4["Squash & Merge -> Auto SemVer Tag & Release"]
    end

    S2 --> P1
    P3 --> E1
    E4 -.->|"Next pending task until 0 remain"| E1
```

---

## Available Reusable Workflows

| Workflow | Trigger | Purpose |
| :--- | :--- | :--- |
| `.github/workflows/orchestrate-planning.yml` | `workflow_call` | Injects deterministic gap-analysis and atomic backlog planning guidelines into an unassigned `planning` issue. |
| `.github/workflows/orchestrate-execution.yml` | `workflow_call` | Extracts the next pending `[ ] TASK-XXX` from `BACKLOG.md` and emits a scoped, unassigned `coding` issue. |
| `.github/workflows/pr-guardrails.yml` | `workflow_call` | Validates Conventional Commit PR titles and enforces documentation/code scope boundaries (`docs:` vs `src/`, `chore:` vs `src/`). |
| `.github/workflows/release-on-merge.yml` | `workflow_call` | Computes the next SemVer version on merge to `main`, updates `CHANGELOG.md`, creates the Git tag, and publishes a GitHub Release. |

---

## Architecture, Permissions & Security Boundaries

```mermaid
flowchart TB
    subgraph ClientRepo["Your Repository (owner/repo)"]
        FILES["Added by Onboarding PR:<br/>• .github/workflows/orchestrate.yml<br/>• .github/workflows/pr-guardrails.yml<br/>• .github/workflows/release.yml<br/>• AGENTS.md, CONTRIBUTING.md, cliff.toml"]
        SEC["Isolated Repo Secret:<br/>GOVERNANCE_ENGINE_SSH_KEY<br/><i>(Read-only SSH key scoped exclusively to this repo)</i>"]
    end

    subgraph App["Smartango Governance Engine (GitHub App)"]
        PERM["Permissions Granted by Client:<br/>• Contents & Workflows: Read/Write (onboarding PR only)<br/>• Issues & Pull Requests: Read/Write (task creation & checks)<br/>• Secrets: Write-only (injects dedicated SSH key)<br/>• Zero access to unselected repositories<br/>• Cannot read any existing repository secrets"]
    end

    App -->|"1. Provisioned upon approval"| ClientRepo
    FILES -->|"2. Runtime read-only checkout<br/>(purged immediately after step)"| Engine["Smartango Private Engine"]
```

---

## Activation & Onboarding (Opt-In)

1. **Install the GitHub App:** Install the **[Smartango Governance Engine](https://github.com/apps/smartango-governance-engine)** GitHub App on the target repository (`owner/repo`).
2. **Account Activation:** Once your repository registration is approved by Smartango, automated provisioning configures the dedicated repository secret (`GOVERNANCE_ENGINE_SSH_KEY`), creates standard labels (`spec`, `planning`, `coding`), and opens a Pull Request with minimal caller workflows and conventions.
3. **Merge & Run:** Merge the onboarding Pull Request to enable automated PR guardrails, SemVer releases on merge, and on-demand `plan` / `next-task` dispatch.

---

## Opt-In vs. Opt-Out (Zero Application Lock-In)

| Stage | Action Required | Impact on Your Repository |
| :--- | :--- | :--- |
| **Opt-In** | Install the GitHub App and merge 1 automated onboarding PR. | Adds 3 thin caller workflows (~15 lines each), `AGENTS.md`, `CONTRIBUTING.md`, `cliff.toml`, and `GOVERNANCE_ENGINE_SSH_KEY`. |
| **Daily Operation** | Dispatch `plan` or `next-task` from Actions; merge validated PRs. | Your source code (`src/`, `tests/`), `spec.md`, `BACKLOG.md`, and `CHANGELOG.md` remain 100% standard Git/Markdown files. |
| **Opt-Out** | Uninstall the GitHub App and delete the 3 `.github/workflows/*.yml` caller files. | **What stops:** AI planning/task orchestration and automated PR guardrails.<br>**What stays intact:** 100% of your codebase, Git history, SemVer tags, `CHANGELOG.md`, and `spec.md` with zero runtime dependencies. |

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
```

---

## License & Terms

The workflow wrappers in this repository are provided for integration with authorized **Smartango** services. The underlying governance engine, prompt architectures, and orchestration tooling remain the exclusive proprietary property of **Daniele Cruciani / Smartango**.

