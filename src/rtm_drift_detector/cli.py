"""CLI for rtm-drift-detector."""

from __future__ import annotations

import argparse

from rtm_drift_detector.engine import audit_rtm, generate_rtm_corpus


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="rtm-drift")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("audit")
    args = parser.parse_args(argv)
    if args.cmd == "audit":
        res = audit_rtm(generate_rtm_corpus())
        print(
            f"rtm-drift-detector: id_linked={res['id_linked_pct']}%, "
            f"semantic_exact={res['exact_matches']}/{res['true_drifts']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
