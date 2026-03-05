# Runbook: Safe releases with low friction

## Objective

Keep daily shipping velocity without turning deployments into roulette.

## Checklist

- Pin GitHub Actions (avoid `@main` / floating refs).
- Add `concurrency` to avoid overlapping deployments.
- Use minimal `permissions` (explicit allow-list).
- Ensure tests are a hard gate (no `continue-on-error` for test steps).
- Ensure PR + push triggers exist and checks run consistently.

## When to run

- Every change to CI workflows, deployment configuration, or release automation.

