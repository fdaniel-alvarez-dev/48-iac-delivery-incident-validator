# Security

## Principles

- **No secrets in the repo**: sample inputs are sanitized; the validator flags patterns that *would* be a secret-handling failure.
- **Least privilege by default**: CI should run with the minimal required permissions.
- **Auditability**: findings include evidence and links to runbook steps, so decisions are reviewable.

## Secret handling guardrails

- `.gitignore` blocks `.env*`, keys, tfstate, and credential-like files.
- The validator checks for “inline secret” signals inside `examples/` (without storing real secrets).
- CI workflow checks flag obvious footguns such as printing environment or using unsafe patterns.

## Compliance posture (SOC 2 / HIPAA-aware, portfolio demo)

This repo demonstrates *controls-as-code thinking*:
- encryption-at-rest expectation
- access logging expectation
- incident postmortems and change review expectations

It does **not** implement a full compliance program.

