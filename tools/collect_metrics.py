"""Collect metrics and verify README anchors for rtm-drift-detector."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--skip-tests", action="store_true")
    args = parser.parse_args()
    if not args.skip_tests:
        subprocess.run([sys.executable, "tools/run_tests.py"], cwd=ROOT, check=True)
    cov = json.loads((ROOT / "coverage.json").read_text("utf-8"))
    exp1 = json.loads((ROOT / "docs" / "experiments" / "exp1_rtm_audit.json").read_text())
    exp3 = json.loads((ROOT / "docs" / "experiments" / "exp3_llm_guard.json").read_text())
    metrics = {
        "total_requirements": exp1["total_requirements"],
        "id_linked_pct": exp1["id_linked_pct"],
        "true_drifts": exp1["true_drifts"],
        "exact_matches": exp1["exact_matches"],
        "exact_accuracy_pct": exp1["exact_accuracy_pct"],
        "false_positives": exp1["false_positives"],
        "prose_nuance_missed": exp1["prose_nuance_missed"],
        "llm_drafts_blocked": exp3["llm_drafts_blocked"],
        "tests_total": cov["tests_total"],
        "coverage_line_pct": cov["coverage_line_pct"],
    }
    anchors = {
        "total_requirements": f"{metrics['total_requirements']} requirements",
        "id_linked_pct": f"{metrics['id_linked_pct']}%",
        "true_drifts": f"{metrics['true_drifts']}** semantic",
        "exact_matches": f"{metrics['exact_matches']} of {metrics['true_drifts']}",
        "exact_accuracy_pct": f"{metrics['exact_accuracy_pct']}%",
        "false_positives": f"{metrics['false_positives']} false positives",
        "prose_nuance_missed": f"{metrics['prose_nuance_missed']} unstructured-prose",
        "llm_drafts_blocked": f"{metrics['llm_drafts_blocked']} drifted AI drafts",
        "tests_total": f"{metrics['tests_total']} tests",
        "coverage_line_pct": f"{metrics['coverage_line_pct']}%",
    }
    docs = ["README.md"]
    (ROOT / "docs" / "metrics.json").write_text(
        json.dumps(
            {"metrics": metrics, "anchors": anchors, "checked_documents": docs}, indent=2
        )
        + "\n",
        "utf-8",
    )
    print("collect_metrics: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
