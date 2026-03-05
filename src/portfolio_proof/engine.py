from __future__ import annotations

import pathlib

from .model import CheckResults, Finding, FindingLevel, Severity
from .parsing import load_examples_bundle
from .policies import (
    check_ci_delivery_guardrails,
    check_iac_drift_and_guardrails,
    check_incident_hygiene,
    check_security_controls,
)


def run_checks(examples_dir: pathlib.Path) -> CheckResults:
    bundle = load_examples_bundle(examples_dir)
    findings: list[Finding] = []

    findings.extend(check_iac_drift_and_guardrails(bundle))
    findings.extend(check_ci_delivery_guardrails(bundle))
    findings.extend(check_incident_hygiene(bundle))
    findings.extend(check_security_controls(bundle))

    has_failures = any(f.level == FindingLevel.FAIL for f in findings)
    return CheckResults(
        examples_dir=examples_dir,
        findings=sorted(findings, key=lambda f: (f.level.value, -f.severity.value, f.id)),
        has_failures=has_failures,
    )

