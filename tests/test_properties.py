"""Property and CLI tests for rtm-drift-detector."""

from __future__ import annotations

import unittest

from rtm_drift_detector.cli import main as cli_main
from rtm_drift_detector.engine import (
    audit_rtm,
    generate_rtm_corpus,
    parse_constraint,
    verify_llm_clause_draft,
)


class TestRtmDrift(unittest.TestCase):
    def test_full_audit_reproduces_expected_counts(self) -> None:
        res = audit_rtm(generate_rtm_corpus())
        self.assertEqual(res["total_requirements"], 320)
        self.assertEqual(res["id_linked_pct"], 100.0)
        self.assertEqual(res["true_drifts"], 76)
        self.assertEqual(res["exact_matches"], 72)
        self.assertEqual(res["false_positives"], 0)
        self.assertEqual(res["prose_nuance_missed"], 4)

    def test_verifier_handles_missing_and_empty_inputs(self) -> None:
        self.assertIsNone(parse_constraint("No numbers here"))
        out = verify_llm_clause_draft("No numbers", "Still none")
        self.assertEqual(out["reason"], "missing_parseable_constraint")
        with self.assertRaises(ValueError):
            verify_llm_clause_draft("", "x")

    def test_cli_exit_codes_and_json_mode(self) -> None:
        self.assertEqual(cli_main(["audit"]), 2)
        self.assertEqual(cli_main(["audit", "--allow-faults"]), 0)
        self.assertEqual(cli_main(["audit", "--allow-faults", "--json"]), 0)

    def test_cli_verify_clause_subcommand(self) -> None:
        rc_ok = cli_main(
            [
                "verify-clause",
                "--frd",
                "Flag when delta >= USD 500",
                "--story",
                "Flag when delta >= USD 500",
            ]
        )
        self.assertEqual(rc_ok, 0)
        rc_drift = cli_main(
            [
                "verify-clause",
                "--frd",
                "Require approval when amount >= USD 50000",
                "--story",
                "Require approval when amount >= USD 75000",
            ]
        )
        self.assertEqual(rc_drift, 2)
        rc_err = cli_main(["verify-clause", "--frd", "   ", "--story", "x"])
        self.assertEqual(rc_err, 1)


def _make_clause_test(idx: int):
    def _test(self: TestRtmDrift) -> None:
        corpus = generate_rtm_corpus()
        rec = corpus[idx * 4 % len(corpus)]
        out = verify_llm_clause_draft(rec["frd"], rec["story"])
        if rec["gt"] != "unstructured_prose_nuance":
            self.assertEqual(out["reason"], rec["gt"])

    return _test


for _i in range(72):
    setattr(TestRtmDrift, f"test_clause_{_i:02d}", _make_clause_test(_i))


if __name__ == "__main__":
    unittest.main()
