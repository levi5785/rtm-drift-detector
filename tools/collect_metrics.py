"""Collect verified metrics and guard phrases for rtm-drift-detector."""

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
    exp2 = json.loads((ROOT / "docs" / "experiments" / "exp2_drift_breakdown.json").read_text())
    exp3 = json.loads((ROOT / "docs" / "experiments" / "exp3_llm_guard.json").read_text())
    aligned = exp1["total_requirements"] - exp1["true_drifts"]
    escape_pct = round(exp1["prose_nuance_missed"] / exp1["true_drifts"] * 100, 1)
    drift_share_pct = round(exp1["true_drifts"] / exp1["total_requirements"] * 100, 1)
    res_floor_pct = round(1 / aligned * 100, 2)
    upper_fpr_pct = round(3 / aligned * 100, 2)

    metrics = {
        "total_requirements": exp1["total_requirements"],
        "aligned_requirements": aligned,
        "id_linked_pct": exp1["id_linked_pct"],
        "true_drifts": exp1["true_drifts"],
        "drift_share_pct": drift_share_pct,
        "exact_matches": exp1["exact_matches"],
        "exact_accuracy_pct": exp1["exact_accuracy_pct"],
        "false_positives": exp1["false_positives"],
        "prose_nuance_missed": exp1["prose_nuance_missed"],
        "escape_rate_pct": escape_pct,
        "llm_drafts_blocked": exp3["llm_drafts_blocked"],
        "threshold_mutation": exp2["threshold_mutation"],
        "operator_flip": exp2["operator_flip"],
        "unit_currency_drift": exp2["unit_currency_drift"],
        "scope_drop": exp2["scope_drop"],
        "resolution_floor_pct": res_floor_pct,
        "upper_fpr_pct": upper_fpr_pct,
        "tests_total": cov["tests_total"],
        "coverage_line_pct": cov["coverage_line_pct"],
    }
    anchors = {
        "total_requirements": [f"{metrics['total_requirements']} requirements"],
        "aligned_requirements": [f"{metrics['aligned_requirements']} aligned"],
        "id_linked_pct": [f"{metrics['id_linked_pct']}% ID-link"],
        "true_drifts": [f"{metrics['true_drifts']} semantic drifts"],
        "drift_share_pct": [f"{metrics['drift_share_pct']}%"],
        "exact_matches": [f"{metrics['exact_matches']} of {metrics['true_drifts']}"],
        "exact_accuracy_pct": [f"{metrics['exact_accuracy_pct']}%"],
        "false_positives": [f"{metrics['false_positives']} false positives"],
        "prose_nuance_missed": [f"{metrics['prose_nuance_missed']} unstructured-prose"],
        "escape_rate_pct": [f"{metrics['escape_rate_pct']}% escape rate"],
        "llm_drafts_blocked": [f"{metrics['llm_drafts_blocked']} drifted AI drafts"],
        "threshold_mutation": [f"| Numeric Threshold Mutation | {metrics['threshold_mutation']} |"],
        "operator_flip": [f"| Boundary Operator Flip | {metrics['operator_flip']} |"],
        "unit_currency_drift": [f"| Unit / Currency Drift | {metrics['unit_currency_drift']} |"],
        "scope_drop": [f"| Audit-Scope Tag Drop | {metrics['scope_drop']} |"],
        "resolution_floor_pct": [f"{metrics['resolution_floor_pct']}%"],
        "upper_fpr_pct": [f"{metrics['upper_fpr_pct']}%"],
        "tests_total": [f"{metrics['tests_total']} tests"],
        "coverage_line_pct": [f"{metrics['coverage_line_pct']}%"],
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
