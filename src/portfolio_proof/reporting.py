from __future__ import annotations

import datetime as dt

from .model import CheckResults, FindingLevel, Severity


def _sev_label(sev: Severity) -> str:
    return {
        Severity.LOW: "LOW",
        Severity.MEDIUM: "MEDIUM",
        Severity.HIGH: "HIGH",
        Severity.CRITICAL: "CRITICAL",
    }[sev]


def render_markdown_report(results: CheckResults) -> str:
    now = dt.datetime.now(tz=dt.timezone.utc).isoformat(timespec="seconds")
    lines: list[str] = []
    lines.append("# IaC / Delivery / Incident Risk Report")
    lines.append("")
    lines.append(f"- Generated: `{now}`")
    lines.append(f"- Examples bundle: `{results.examples_dir.as_posix()}`")
    lines.append(f"- Key-control status: `{'FAIL' if results.has_failures else 'PASS'}`")
    lines.append("")
    lines.append("## Executive summary")
    lines.append("")
    lines.append(
        "This report turns common scale-up risks into deterministic checks you can gate in CI: "
        "IaC drift, unsafe delivery workflows, and incident hygiene gaps."
    )
    lines.append("")

    lines.append("## Findings")
    lines.append("")
    if not results.findings:
        lines.append("- No findings.")
        lines.append("")
        return "\n".join(lines)

    lines.append("| Level | Severity | ID | Title | Maps to pain point |")
    lines.append("|---|---|---|---|---|")
    for f in results.findings:
        lines.append(
            f"| {f.level.value} | {_sev_label(f.severity)} | `{f.id}` | {f.title} | {f.maps_to_pain_point} |"
        )
    lines.append("")

    lines.append("## Details and guardrails")
    lines.append("")
    for f in results.findings:
        lines.append(f"### {f.level.value} / {_sev_label(f.severity)} — {f.title}")
        lines.append("")
        lines.append(f"- ID: `{f.id}`")
        lines.append(f"- Evidence: {f.evidence}")
        lines.append(f"- Recommendation: {f.recommendation}")
        lines.append(f"- Runbook: `{f.runbook}`")
        lines.append("")

    lines.append("## Validation result")
    lines.append("")
    if results.has_failures:
        lines.append("- `validate` would exit non-zero: key controls failed.")
    else:
        lines.append("- `validate` would exit 0: key controls passed.")
    lines.append("")
    lines.append("## Notes for interview discussion")
    lines.append("")
    lines.append(
        "- How this reduces drift: pinning + remote state + parity checks turn infra changes into reviewable deltas."
    )
    lines.append(
        "- How this reduces release risk: action pinning, permissions allow-lists, concurrency, and test gates prevent common CI footguns."
    )
    lines.append(
        "- How this improves reliability: postmortem/runbook requirements and MTTR/MTTD visibility standardize response under pressure."
    )
    lines.append("")
    return "\n".join(lines)

