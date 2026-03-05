# Architecture

## Goal

Provide a small, deterministic validator that turns “tribal knowledge” around IaC, delivery, and incident response into **repeatable checks** and **runbooks**.

## Data flow

1. Read an examples bundle (`--examples` directory):
   - `iac/desired_state.json`
   - `ci/github_actions_ci.yml`
   - `incidents/incidents.json`
   - `security/controls.json`
2. Run checks (policy rules + hygiene heuristics).
3. Emit:
   - `artifacts/report.md` (for humans)
   - exit code (for CI via `validate`)

## Threat model notes (portfolio-level)

- **Accidental secret exposure**: avoid committing `.env*`, keys, tfstate, and don’t print tokens in logs.
- **Supply-chain drift**: pin CI actions and IaC versions; prefer deterministic builds.
- **Privilege creep**: require minimal GitHub Actions permissions; treat service accounts as least-privilege.
- **On-call fragility**: require runbooks and postmortems for high-severity incidents.

