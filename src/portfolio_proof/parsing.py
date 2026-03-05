from __future__ import annotations

import json
import pathlib

from .model import ExamplesBundle


def _read_text(path: pathlib.Path) -> str:
    return path.read_text(encoding="utf-8")


def _read_json(path: pathlib.Path) -> dict:
    return json.loads(_read_text(path))


def load_examples_bundle(examples_dir: pathlib.Path) -> ExamplesBundle:
    if not examples_dir.exists():
        raise FileNotFoundError(f"Examples directory not found: {examples_dir}")

    iac = _read_json(examples_dir / "iac" / "desired_state.json")
    ci = _read_text(examples_dir / "ci" / "github_actions_ci.yml")
    incidents = _read_json(examples_dir / "incidents" / "incidents.json")
    security = _read_json(examples_dir / "security" / "controls.json")

    return ExamplesBundle(
        iac_desired_state=iac,
        ci_workflow_text=ci,
        incidents=incidents,
        security_controls=security,
    )

