from __future__ import annotations

import datetime as dt
import re

from .model import ExamplesBundle, Finding, FindingLevel, Severity


_PAIN_IAC = "Infrastructure drift and fragile automation (IaC consistency across environments)."
_PAIN_DELIVERY = "Delivery friction (slow/flaky CI/CD and risky releases)."
_PAIN_RELIABILITY = "Reliability under on-call pressure (reduce incidents, shorten MTTR, make failures boring)."


def _finding(
    *,
    id: str,
    level: FindingLevel,
    severity: Severity,
    title: str,
    evidence: str,
    recommendation: str,
    runbook: str,
    pain: str,
) -> Finding:
    return Finding(
        id=id,
        level=level,
        severity=severity,
        title=title,
        evidence=evidence,
        recommendation=recommendation,
        runbook=runbook,
        maps_to_pain_point=pain,
    )


def check_iac_drift_and_guardrails(bundle: ExamplesBundle) -> list[Finding]:
    iac = bundle.iac_desired_state
    envs: dict = iac.get("environments", {})
    findings: list[Finding] = []

    def is_floating(version: str | None) -> bool:
        if version is None:
            return True
        v = version.strip()
        return v in {"", "*"} or v.endswith("x") or v in {"main", "master", "latest"}

    for env_name, env in envs.items():
        tf = (env or {}).get("terraform", {})
        req_tf = tf.get("required_version")
        if is_floating(req_tf):
            findings.append(
                _finding(
                    id=f"IAC-REQ-TF-{env_name}",
                    level=FindingLevel.FAIL,
                    severity=Severity.HIGH,
                    title=f"{env_name}: Terraform version is not pinned",
                    evidence=f"required_version={req_tf!r}",
                    recommendation="Pin `required_version` (and enforce via CI) to reduce drift across machines.",
                    runbook="docs/runbooks/iac-drift-guardrails.md",
                    pain=_PAIN_IAC,
                )
            )

        providers: dict = tf.get("required_providers", {}) or {}
        for provider, version in providers.items():
            if is_floating(str(version)):
                findings.append(
                    _finding(
                        id=f"IAC-PROVIDER-{env_name}-{provider}",
                        level=FindingLevel.FAIL,
                        severity=Severity.HIGH,
                        title=f"{env_name}: Provider version is not pinned ({provider})",
                        evidence=f"{provider}={version!r}",
                        recommendation="Pin provider versions (e.g., `~> 5.20`) to avoid surprise upgrades.",
                        runbook="docs/runbooks/iac-drift-guardrails.md",
                        pain=_PAIN_IAC,
                    )
                )

        backend = tf.get("backend", {}) or {}
        if backend.get("type") in {None, "local"}:
            findings.append(
                _finding(
                    id=f"IAC-STATE-{env_name}",
                    level=FindingLevel.FAIL,
                    severity=Severity.CRITICAL,
                    title=f"{env_name}: Remote state/locking not enforced",
                    evidence=f"backend={backend!r}",
                    recommendation="Use remote state with locking for shared environments to prevent state corruption.",
                    runbook="docs/runbooks/iac-drift-guardrails.md",
                    pain=_PAIN_IAC,
                )
            )

        for module in tf.get("modules", []) or []:
            ref = (module or {}).get("ref")
            if is_floating(str(ref)):
                findings.append(
                    _finding(
                        id=f"IAC-MODULE-{env_name}-{module.get('name','module')}",
                        level=FindingLevel.FAIL,
                        severity=Severity.HIGH,
                        title=f"{env_name}: Module ref is floating",
                        evidence=f"module={module.get('name')!r} ref={ref!r}",
                        recommendation="Pin module refs (tag/commit) so reviews reflect what will be applied.",
                        runbook="docs/runbooks/iac-drift-guardrails.md",
                        pain=_PAIN_IAC,
                    )
                )

        admin_cidrs = ((env or {}).get("network", {}) or {}).get("admin_ports_allowed_cidrs", []) or []
        if any(cidr == "0.0.0.0/0" for cidr in admin_cidrs):
            findings.append(
                _finding(
                    id=f"IAC-NET-{env_name}-ADMIN",
                    level=FindingLevel.FAIL,
                    severity=Severity.CRITICAL,
                    title=f"{env_name}: Admin ports exposed to the public internet",
                    evidence=f"admin_ports_allowed_cidrs={admin_cidrs!r}",
                    recommendation="Remove `0.0.0.0/0` from admin access. Use VPN/IAP/bastion and strict allow-lists.",
                    runbook="docs/runbooks/iac-drift-guardrails.md",
                    pain=_PAIN_IAC,
                )
            )

    # Environment parity: baseline tags should include owner + data classification in all envs.
    required_tag_keys = {"owner", "data_classification"}
    missing_by_env: dict[str, set[str]] = {}
    for env_name, env in envs.items():
        tags = (env or {}).get("baseline_tags", {}) or {}
        missing = {k for k in required_tag_keys if k not in tags}
        if missing:
            missing_by_env[env_name] = missing
    if missing_by_env:
        findings.append(
            _finding(
                id="IAC-PARITY-TAGS",
                level=FindingLevel.FAIL,
                severity=Severity.MEDIUM,
                title="Environment parity gap: baseline tags missing",
                evidence=", ".join(f"{k}: missing {sorted(v)}" for k, v in sorted(missing_by_env.items())),
                recommendation="Make baseline tags consistent across environments to improve auditability and reduce drift.",
                runbook="docs/runbooks/iac-drift-guardrails.md",
                pain=_PAIN_IAC,
            )
        )

    return findings


def check_ci_delivery_guardrails(bundle: ExamplesBundle) -> list[Finding]:
    text = bundle.ci_workflow_text
    findings: list[Finding] = []

    # Action pinning: flag uses that appear to float (main/master) or omit @
    for match in re.finditer(r"uses:\s*([^\s]+)", text):
        uses = match.group(1).strip()
        if "@" not in uses or uses.endswith("@main") or uses.endswith("@master"):
            findings.append(
                _finding(
                    id=f"CI-ACTIONS-PIN-{uses}",
                    level=FindingLevel.FAIL,
                    severity=Severity.HIGH,
                    title="CI uses unpinned GitHub Action",
                    evidence=f"uses: {uses}",
                    recommendation="Pin actions to a stable ref (major tag or commit SHA) to reduce supply-chain drift.",
                    runbook="docs/runbooks/delivery-safe-releases.md",
                    pain=_PAIN_DELIVERY,
                )
            )

    if "permissions:" not in text:
        findings.append(
            _finding(
                id="CI-PERMISSIONS-MISSING",
                level=FindingLevel.FAIL,
                severity=Severity.HIGH,
                title="CI workflow does not declare minimal permissions",
                evidence="No `permissions:` block found.",
                recommendation="Add explicit `permissions:` with the minimal allow-list (e.g., `contents: read`).",
                runbook="docs/runbooks/delivery-safe-releases.md",
                pain=_PAIN_DELIVERY,
            )
        )
    if re.search(r"permissions:\s*write-all", text):
        findings.append(
            _finding(
                id="CI-PERMISSIONS-WRITEALL",
                level=FindingLevel.FAIL,
                severity=Severity.CRITICAL,
                title="CI workflow requests write-all permissions",
                evidence="permissions: write-all",
                recommendation="Replace with a minimal allow-list; only grant write permissions when required for a step.",
                runbook="docs/runbooks/delivery-safe-releases.md",
                pain=_PAIN_DELIVERY,
            )
        )

    if "concurrency:" not in text:
        findings.append(
            _finding(
                id="CI-CONCURRENCY-MISSING",
                level=FindingLevel.WARN,
                severity=Severity.MEDIUM,
                title="CI workflow missing concurrency control",
                evidence="No `concurrency:` block found.",
                recommendation="Add concurrency to prevent overlapping runs (especially deploy workflows).",
                runbook="docs/runbooks/delivery-safe-releases.md",
                pain=_PAIN_DELIVERY,
            )
        )

    if re.search(r"continue-on-error:\s*true", text):
        findings.append(
            _finding(
                id="CI-TEST-SOFTFAIL",
                level=FindingLevel.FAIL,
                severity=Severity.HIGH,
                title="CI allows soft-failing steps",
                evidence="continue-on-error: true",
                recommendation="Tests should be a hard gate; remove soft-fail for critical steps.",
                runbook="docs/runbooks/delivery-safe-releases.md",
                pain=_PAIN_DELIVERY,
            )
        )

    if re.search(r"\brun:\s*env\b", text):
        findings.append(
            _finding(
                id="CI-ENV-PRINT",
                level=FindingLevel.WARN,
                severity=Severity.MEDIUM,
                title="CI prints full environment (risk of leaking secrets)",
                evidence="run: env",
                recommendation="Avoid printing full env. Log only non-sensitive diagnostics and use redaction where needed.",
                runbook="docs/runbooks/delivery-safe-releases.md",
                pain=_PAIN_DELIVERY,
            )
        )

    # Basic test gate signal
    if not re.search(r"make\s+test|python\s+-m\s+unittest", text):
        findings.append(
            _finding(
                id="CI-TESTS-MISSING",
                level=FindingLevel.FAIL,
                severity=Severity.HIGH,
                title="CI workflow does not run tests",
                evidence="No test command found (make test / python -m unittest).",
                recommendation="Add a deterministic test step and gate merges on it.",
                runbook="docs/runbooks/delivery-safe-releases.md",
                pain=_PAIN_DELIVERY,
            )
        )

    return findings


def _parse_ts(value: str) -> dt.datetime:
    # Expect RFC3339/ISO8601 with Z.
    if not value.endswith("Z"):
        raise ValueError(f"Timestamp must be UTC with Z: {value}")
    return dt.datetime.fromisoformat(value.replace("Z", "+00:00"))


def check_incident_hygiene(bundle: ExamplesBundle) -> list[Finding]:
    data = bundle.incidents
    incidents = data.get("incidents", []) or []
    findings: list[Finding] = []

    sev12_missing_postmortem = []
    mttr_minutes: list[int] = []
    mttd_minutes: list[int] = []

    for inc in incidents:
        inc_id = inc.get("id", "INC-UNKNOWN")
        sev = int(inc.get("severity", 3))
        postmortem = inc.get("postmortem_url")
        runbook_used = inc.get("runbook_used")

        started = _parse_ts(inc["started_at"])
        detected = _parse_ts(inc["detected_at"])
        resolved = _parse_ts(inc["resolved_at"])

        mttd = int((detected - started).total_seconds() // 60)
        mttr = int((resolved - detected).total_seconds() // 60)
        mttd_minutes.append(max(0, mttd))
        mttr_minutes.append(max(0, mttr))

        if sev <= 2 and not postmortem:
            sev12_missing_postmortem.append(inc_id)
        if sev <= 2 and not runbook_used:
            findings.append(
                _finding(
                    id=f"INC-RUNBOOK-{inc_id}",
                    level=FindingLevel.FAIL,
                    severity=Severity.HIGH,
                    title="High-severity incident missing runbook reference",
                    evidence=f"{inc_id}: severity={sev} runbook_used={runbook_used!r}",
                    recommendation="Require a runbook link in the incident ticket so responders share the same first steps.",
                    runbook="docs/runbooks/incident-response-boring-failures.md",
                    pain=_PAIN_RELIABILITY,
                )
            )

    if sev12_missing_postmortem:
        findings.append(
            _finding(
                id="INC-POSTMORTEM-SEV12",
                level=FindingLevel.FAIL,
                severity=Severity.CRITICAL,
                title="Missing postmortems for Sev1/Sev2 incidents",
                evidence=f"Missing postmortem_url for: {', '.join(sorted(sev12_missing_postmortem))}",
                recommendation="Require postmortems for Sev1/Sev2 to prevent repeat incidents and improve architecture over time.",
                runbook="docs/runbooks/incident-response-boring-failures.md",
                pain=_PAIN_RELIABILITY,
            )
        )

    if incidents:
        avg_mttr = sum(mttr_minutes) / max(1, len(mttr_minutes))
        avg_mttd = sum(mttd_minutes) / max(1, len(mttd_minutes))
        findings.append(
            _finding(
                id="INC-METRICS-SUMMARY",
                level=FindingLevel.WARN,
                severity=Severity.LOW,
                title="Incident metrics summary (portfolio signal)",
                evidence=f"incidents={len(incidents)} avg_mttd_min={avg_mttd:.1f} avg_mttr_min={avg_mttr:.1f}",
                recommendation="Track MTTD/MTTR over time and set targets; flag regressions during reliability review.",
                runbook="docs/runbooks/incident-response-boring-failures.md",
                pain=_PAIN_RELIABILITY,
            )
        )

    return findings


def check_security_controls(bundle: ExamplesBundle) -> list[Finding]:
    sec = bundle.security_controls
    controls = sec.get("controls", {}) or {}
    findings: list[Finding] = []

    secrets = controls.get("secrets_management", {}) or {}
    inline_allowed = bool(secrets.get("inline_secrets_allowed", False))
    allowed_sources = set(secrets.get("allowed_sources", []) or [])
    if inline_allowed or "inline" in allowed_sources:
        findings.append(
            _finding(
                id="SEC-SECRETS-INLINE",
                level=FindingLevel.FAIL,
                severity=Severity.CRITICAL,
                title="Secrets may be stored inline (high risk for SOC2/HIPAA-aware systems)",
                evidence=f"allowed_sources={sorted(allowed_sources)} inline_secrets_allowed={inline_allowed}",
                recommendation="Require env/secret-manager sources only; never store secrets inline in config or IaC.",
                runbook="docs/runbooks/delivery-safe-releases.md",
                pain=_PAIN_DELIVERY,
            )
        )

    audit = controls.get("audit_logging", {}) or {}
    if not bool(audit.get("enabled", False)):
        findings.append(
            _finding(
                id="SEC-AUDIT-LOGGING",
                level=FindingLevel.FAIL,
                severity=Severity.HIGH,
                title="Audit logging is not enabled",
                evidence=f"audit_logging={audit!r}",
                recommendation="Enable audit logging to support incident investigation and compliance evidence.",
                runbook="docs/runbooks/incident-response-boring-failures.md",
                pain=_PAIN_RELIABILITY,
            )
        )

    enc = controls.get("encryption", {}) or {}
    if not (bool(enc.get("at_rest", False)) and bool(enc.get("in_transit", False))):
        findings.append(
            _finding(
                id="SEC-ENCRYPTION",
                level=FindingLevel.FAIL,
                severity=Severity.HIGH,
                title="Encryption expectations not met",
                evidence=f"encryption={enc!r}",
                recommendation="Require encryption in transit and at rest for PII/payment-related data.",
                runbook="docs/security.md",
                pain=_PAIN_RELIABILITY,
            )
        )

    return findings
