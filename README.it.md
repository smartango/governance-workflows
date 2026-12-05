# Smartango Governance Workflows

*[Read in English](./README.md)*

Entrypoint pubblici e riutilizzabili di GitHub Actions (`workflow_call`) per **Smartango AI Engineering Governance**.

Questo repository espone interfacce workflow sottili e standardizzate che collegano i repository autorizzati dei clienti al motore privato di governance di Smartango — garantendo allineamento alle specifiche, esecuzione atomica dei task, validazione Conventional Commits e rilasci SemVer automatici senza sporcare il codice applicativo con script di orchestrazione.

---

## Come Cambia il Tuo Modo di Lavorare

Invece di lasciare che gli agenti AI generino modifiche incontrollate su decine di file contemporaneamente, lo sviluppo segue un ciclo deterministico in tre fasi con gate espliciti di approvazione umana:

```mermaid
flowchart LR
    subgraph Gate1["1. Spec-Only (Umano + AI)"]
        S1["Modifica solo spec.md"] --> S2["Review & Merge PR"]
    end

    subgraph Gate2["2. Plan-Atomic (AI -> Umano)"]
        P1["Gap analysis: spec.md vs src/"] --> P2["Genera 3–5 task atomici in BACKLOG.md"]
        P2 --> P3["Review & Merge BACKLOG.md"]
    end

    subgraph Gate3["3. Implement-Atomic (Loop)"]
        E1["Emette 1 issue 'coding' non assegnata"] --> E2["Assegni a Copilot / Agente AI"]
        E2 --> E3["PR atomica + Guardrail CI"]
        E3 --> E4["Squash & Merge -> Tag SemVer & Release automatici"]
    end

    S2 --> P1
    P3 --> E1
    E4 -.->|"Prossimo task fino a 0 pending"| E1
```

---

## Reusable Workflows Disponibili

| Workflow | Trigger | Scopo |
| :--- | :--- | :--- |
| `.github/workflows/orchestrate-planning.yml` | `workflow_call` | Inietta le regole deterministiche di gap analysis e pianificazione atomica del backlog dentro una issue `planning` non assegnata. |
| `.github/workflows/orchestrate-execution.yml` | `workflow_call` | Estrae il prossimo task aperto `[ ] TASK-XXX` da `BACKLOG.md` ed emette una issue `coding` circoscritta e non assegnata. |
| `.github/workflows/pr-guardrails.yml` | `workflow_call` | Valida i titoli PR secondo Conventional Commits e blocca violazioni di perimetro (`docs:` vs `src/`, `chore:` vs `src/`). |
| `.github/workflows/release-on-merge.yml` | `workflow_call` | Calcola la versione SemVer successiva al merge su `main`, aggiorna `CHANGELOG.md`, crea il tag Git e pubblica una GitHub Release. |

---

## Architettura, Permessi e Confini di Sicurezza

```mermaid
flowchart TB
    subgraph ClientRepo["Tuo Repository (owner/repo)"]
        FILES["Aggiunti dalla PR di onboarding:<br/>• .github/workflows/orchestrate.yml<br/>• .github/workflows/pr-guardrails.yml<br/>• .github/workflows/release.yml<br/>• AGENTS.md, CONTRIBUTING.md, cliff.toml"]
        SEC["Secret Isolato del Repo:<br/>GOVERNANCE_ENGINE_SSH_KEY<br/><i>(Chiave SSH in sola lettura dedicata solo a questo repo)</i>"]
    end

    subgraph App["Smartango Governance Engine (GitHub App)"]
        PERM["Permessi concessi dal cliente:<br/>• Contents & Workflows: Read/Write (solo per PR onboarding)<br/>• Issues & Pull Requests: Read/Write (creazione task e check)<br/>• Secrets: Write-only (inietta la chiave SSH dedicata)<br/>• Zero accesso ai repository non selezionati<br/>• Impossibilità di leggere i secret esistenti nel repo"]
    end

    App -->|"1. Provisioning su approvazione"| ClientRepo
    FILES -->|"2. Checkout runtime in sola lettura<br/>(rimosso subito a fine step)"| Engine["Motore Privato Smartango"]
```

---

## Attivazione e Onboarding (Opt-In)

1. **Installa la GitHub App:** Installa la GitHub App **[Smartango Governance Engine](https://github.com)** sul repository target (`owner/repo`).
2. **Attivazione Account:** Una volta approvata la registrazione del repository da parte di Smartango, il provisioning automatico configura il secret dedicato (`GOVERNANCE_ENGINE_SSH_KEY`), crea le label standard (`spec`, `planning`, `coding`) e apre una Pull Request con i workflow caller minimali e le convenzioni.
3. **Merge & Avvio:** Fai merge della Pull Request di onboarding per attivare i guardrail automatici sulle PR, i rilasci SemVer al merge e l'esecuzione su richiesta di `plan` / `next-task`.

---

## Opt-In vs. Opt-Out (Zero Lock-In sul Codice Applicativo)

| Fase | Azione Richiesta | Impatto sul Tuo Repository |
| :--- | :--- | :--- |
| **Opt-In** | Installi la GitHub App e fai merge di 1 PR automatica di onboarding. | Aggiunge 3 file caller sottili (~15 righe ciascuno), `AGENTS.md`, `CONTRIBUTING.md`, `cliff.toml` e `GOVERNANCE_ENGINE_SSH_KEY`. |
| **Uso Quotidiano** | Avvii `plan` o `next-task` da Actions; fai merge delle PR validate. | Il tuo codice sorgente (`src/`, `tests/`), `spec.md`, `BACKLOG.md` e `CHANGELOG.md` restano file Git/Markdown standard al 100%. |
| **Opt-Out** | Disinstalli la GitHub App ed elimini i 3 file `.github/workflows/*.yml`. | **Cosa si ferma:** l'orchestrazione AI (`plan` / `next-task`) e i guardrail automatici sulle PR.<br>**Cosa resta intatto:** il 100% del tuo codice, la storia Git, i tag SemVer, `CHANGELOG.md` e `spec.md` senza alcuna dipendenza residua. |

---

## Esempio di Workflow Caller

I repository autorizzati invocano i workflow di orchestrazione tramite un file minimale sotto `.github/workflows/orchestrate.yml`:

```yaml
name: Governance Orchestration

on:
  workflow_dispatch:
    inputs:
      mode:
        description: "Phase to trigger (plan | next-task)"
        required: true
        default: "next-task"
        type: choice
        options: [plan, next-task]

jobs:
  plan:
    if: github.event.inputs.mode == 'plan'
    uses: smartango/governance-workflows/.github/workflows/orchestrate-planning.yml@main
    secrets:
      GOVERNANCE_ENGINE_SSH_KEY: \${{ secrets.GOVERNANCE_ENGINE_SSH_KEY }}

  next-task:
    if: github.event.inputs.mode == 'next-task'
    uses: smartango/governance-workflows/.github/workflows/orchestrate-execution.yml@main
    secrets:
      GOVERNANCE_ENGINE_SSH_KEY: \${{ secrets.GOVERNANCE_ENGINE_SSH_KEY }}
```

---

## Licenza e Termini

I wrapper workflow contenuti in questo repository sono forniti per l'integrazione con i servizi autorizzati **Smartango**. Il motore di governance sottostante, le architetture dei prompt e gli strumenti di orchestrazione restano proprietà intellettuale esclusiva di **Daniele Cruciani / Smartango**.

