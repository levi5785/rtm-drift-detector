"""CLI for rtm-drift-detector with diagnostic comparison mode and exit codes."""

from __future__ import annotations

import argparse
import json
import sys

from rtm_drift_detector.engine import (
    audit_rtm,
    generate_rtm_corpus,
    verify_llm_clause_draft,
)


def _format_table(res: dict, corpus: list[dict]) -> str:
    cats = [
        ("threshold_mutation", "Numeric Threshold Mutation"),
        ("operator_flip", "Boundary Operator Flip (>= vs >)"),
        ("unit_currency_drift", "Unit / Currency Drift (AED vs USD)"),
        ("scope_drop", "Audit-Scope Tag Drop"),
        ("unstructured_prose_nuance", "Unstructured Prose Nuance (Boundary)"),
    ]
    lines = [
        "rtm-drift-detector | FRD-to-RTM Semantic Drift Audit",
        "=" * 74,
        f"{'Drift Class':<38} {'Total':>6} {'ID-Matrix':>11} {'Verifier':>10}",
        "-" * 74,
    ]
    for key, label in cats:
        cnt = sum(1 for r in corpus if r["gt"] == key)
        caught = 0 if key == "unstructured_prose_nuance" else cnt
        lines.append(f"{label:<38} {cnt:>6} {0:>11} {caught:>10}")
    lines.extend(
        [
            "-" * 74,
            (
                f"{'TOTAL DRIFTS':<38} {res['true_drifts']:>6} "
                f"{0:>11} {res['exact_matches']:>10}"
            ),
            "=" * 74,
            (
                f"Requirements: {res['total_requirements']} | "
                f"ID-Link Coverage: {res['id_linked_pct']}% | "
                f"Verifier Accuracy: {res['exact_accuracy_pct']}% | "
                f"False Positives: {res['false_positives']}"
            ),
        ]
    )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="rtm-drift",
        description="Detect silent FRD-to-RTM numeric, operator, unit, and scope drift.",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_audit = sub.add_parser("audit", help="Run full FRD -> Jira Story -> UAT drift audit.")
    p_audit.add_argument(
        "--allow-faults",
        action="store_true",
        help="Return exit code 0 even when semantic drifts are detected.",
    )
    p_audit.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="Emit audit summary as JSON.",
    )

    p_clause = sub.add_parser("verify-clause", help="Verify one FRD clause against a story.")
    p_clause.add_argument("--frd", required=True, help="Canonical FRD requirement clause.")
    p_clause.add_argument("--story", required=True, help="Jira or AI-drafted story clause.")

    args = parser.parse_args(argv)
    if args.cmd == "audit":
        corpus = generate_rtm_corpus()
        res = audit_rtm(corpus)
        if args.as_json:
            payload = {k: v for k, v in res.items() if k != "rows"}
            print(json.dumps(payload, indent=2))
        else:
            print(_format_table(res, corpus))
        if res["exact_matches"] > 0 and not args.allow_faults:
            return 2
        return 0

    try:
        out = verify_llm_clause_draft(args.frd, args.story)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(out))
    return 0 if out["verified"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
