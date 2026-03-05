from __future__ import annotations

import pathlib
import subprocess
import sys
import tempfile
import unittest


REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]


def _run(args: list[str]) -> subprocess.CompletedProcess[str]:
    env = dict(**{"PYTHONPATH": str(REPO_ROOT / "src")}, **{})
    return subprocess.run(
        [sys.executable, "-m", "portfolio_proof", *args],
        cwd=str(REPO_ROOT),
        env={**env, **dict()},
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )


class CLISmokeTests(unittest.TestCase):
    def test_report_writes_markdown(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            out = pathlib.Path(td) / "report.md"
            cp = _run(["report", "--examples", "examples/bad", "--out", str(out)])
            self.assertEqual(cp.returncode, 0, msg=cp.stderr)
            text = out.read_text(encoding="utf-8")
            self.assertIn("# IaC / Delivery / Incident Risk Report", text)
            self.assertIn("## Findings", text)

    def test_validate_good_passes(self) -> None:
        cp = _run(["validate", "--examples", "examples/good"])
        self.assertEqual(cp.returncode, 0, msg=cp.stderr)

    def test_validate_bad_fails(self) -> None:
        cp = _run(["validate", "--examples", "examples/bad"])
        self.assertNotEqual(cp.returncode, 0, msg=cp.stderr)

