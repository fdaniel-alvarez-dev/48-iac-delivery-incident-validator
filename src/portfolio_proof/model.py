from __future__ import annotations

import dataclasses
import enum
import pathlib


class Severity(enum.IntEnum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4


class FindingLevel(enum.Enum):
    WARN = "WARN"
    FAIL = "FAIL"


@dataclasses.dataclass(frozen=True)
class Finding:
    id: str
    level: FindingLevel
    severity: Severity
    title: str
    evidence: str
    recommendation: str
    runbook: str
    maps_to_pain_point: str


@dataclasses.dataclass(frozen=True)
class ExamplesBundle:
    iac_desired_state: dict
    ci_workflow_text: str
    incidents: dict
    security_controls: dict


@dataclasses.dataclass(frozen=True)
class CheckResults:
    examples_dir: pathlib.Path
    findings: list[Finding]
    has_failures: bool

