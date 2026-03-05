# 48-iac-delivery-incident-validator

Portfolio repo that demonstrates *practical guardrails* for three failure modes that show up as teams scale and ship daily:

1) **Infrastructure drift + fragile IaC**: reviewable, repeatable changes with environment parity checks.
2) **Delivery friction + risky releases**: CI/CD workflow checks that catch unsafe patterns before merge.
3) **Reliability under real on-call pressure**: incident hygiene checks that make failures “boring” (postmortems, SLO signals, MTTR focus).

This is intentionally **stdlib-only Python** so `make setup`, `make demo`, and `make test` work on a clean machine with Python 3.11+.

## Architecture (inputs → checks → outputs → runbooks)

- **Inputs**: sanitized example configs under `examples/` (IaC intent, CI workflow text, incident history, security controls)
- **Checks**: `src/portfolio_proof/` loads inputs and runs policy checks
- **Outputs**: `artifacts/report.md` (human-readable risk report with runbook links)
- **Runbooks**: `docs/runbooks/` (actionable steps tied to findings)

## Quick start

```bash
make setup
make demo
```

Open `artifacts/report.md`.

## CLI

```bash
PYTHONPATH=src python3 -m portfolio_proof report --examples examples/bad --out artifacts/report.md
PYTHONPATH=src python3 -m portfolio_proof validate --examples examples/good
```

- `report`: writes a Markdown report (can include warnings/failures; still exits 0)
- `validate`: exits non-zero when **key controls** fail

## Demo mapping to the pain points

- **IaC drift**: detects unpinned versions, missing remote state/locking, and environment parity gaps.
- **Delivery friction**: detects unsafe CI patterns (unpinned actions, overly broad permissions, no concurrency, missing test gates).
- **Reliability**: summarizes incident hygiene (MTTR/MTTD, postmortem coverage) and flags missing runbooks.

## Security (what’s in-scope / out-of-scope)

In-scope:
- secret/credential guardrails in the sample inputs and CI workflow patterns
- least-privilege checks for pipeline permissions and “don’t echo secrets” checks

Out-of-scope:
- actually provisioning cloud resources (this is a validator, not a deployer)
- real Stripe/GCP credentials (demo uses sanitized config; no secrets)

See `docs/security.md`.

