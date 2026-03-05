# Runbook: IaC drift guardrails

## Objective

Prevent “it worked in staging” drift by making infrastructure changes reviewable, repeatable, and consistent across environments.

## Checklist

- Require pinned provider/module versions (no `"*"` / floating refs).
- Require remote state + state locking (no local-only state for shared environments).
- Enforce environment parity for baseline tags and critical settings.
- Add a “deny list” for risky network exposure (e.g., `0.0.0.0/0` on admin ports).
- Gate merges on `validate` to block key-control regressions.

## When to run

- Every PR that touches IaC definitions or env configuration.

