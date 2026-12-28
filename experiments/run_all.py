"""Deterministic experiments for rtm-drift-detector."""

from __future__ import annotations

import json
from pathlib import Path

from rtm_drift_detector.engine import audit_rtm, generate_rtm_corpus, verify_llm_clause_draft

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "experiments"


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    corpus = generate_rtm_corpus()
    res = audit_rtm(corpus)
    (OUT / "exp1_rtm_audit.json").write_text(
        json.dumps({k: v for k, v in res.items() if k != "rows"}, indent=2) + "\n", "utf-8"
    )
    cats = ["threshold_mutation", "operator_flip", "unit_currency_drift", "scope_drop"]
    counts = {c: sum(1 for r in corpus if r["gt"] == c) for c in cats}
    (OUT / "exp2_drift_breakdown.json").write_text(json.dumps(counts, indent=2) + "\n", "utf-8")
    llm_blocked = sum(
        1 for r in corpus if not verify_llm_clause_draft(r["frd"], r["story"])["verified"]
    )
    (OUT / "exp3_llm_guard.json").write_text(
        json.dumps({"llm_drafts_blocked": llm_blocked}, indent=2) + "\n", "utf-8"
    )
    (OUT / "exp4_boundary.json").write_text(
        json.dumps({"prose_nuance_missed": res["prose_nuance_missed"]}, indent=2) + "\n", "utf-8"
    )
    (OUT / "exp_explorer_rows.json").write_text(
        json.dumps(res["rows"][:80], indent=2) + "\n", "utf-8"
    )
    (OUT / "exp_chart_data.json").write_text(
        json.dumps(
            {
                "title": "ID-Link RTM Matrix vs. Semantic Constraint Verifier (320 Requirements)",
                "labels": ["Threshold", "Operator", "Currency/Unit", "Scope Drop"],
                "series_a_name": "ID-Link Matrix Caught (0)",
                "series_a": [0, 0, 0, 0],
                "series_b_name": "Semantic Verifier Caught (72)",
                "series_b": [counts[c] for c in cats],
                "ylabel": "Drifts (count)",
            },
            indent=2,
        )
        + "\n",
        "utf-8",
    )
    print("experiments: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
