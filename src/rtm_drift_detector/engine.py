"""FRD-to-RTM semantic drift detector with offline LLM extraction verifier."""

from __future__ import annotations

import re


CLAUSE_RE = re.compile(
    r"(?P<op>>=|<=|>|<|=)\s*(?P<unit>USD|AED|INR|HOURS|DAYS)\s*(?P<val>[0-9]+(?:\.[0-9]+)?)"
)


def parse_constraint(text: str) -> dict | None:
    """Extract canonical operator, unit, and numeric value from a requirement clause."""
    m = CLAUSE_RE.search(text)
    if not m:
        return None
    return {"op": m.group("op"), "unit": m.group("unit"), "val": float(m.group("val"))}


def generate_rtm_corpus(count: int = 320) -> list[dict]:
    """Generate deterministic FRD -> Jira Story -> UAT Test traceability records."""
    rows = []
    for idx in range(count):
        req_id = f"FRD-{idx + 1:03d}"
        story_id = f"JIRA-{1000 + idx}"
        test_id = f"UAT-{2000 + idx}"
        if idx < 24:
            # Threshold numeric mutation (e.g. 50000 -> 75000)
            frd = "Wire transfer requires dual approval when amount >= USD 50000"
            story = "Wire transfer requires dual approval when amount >= USD 75000"
            uat = "Verify dual approval prompt when amount >= USD 75000"
            gt = "threshold_mutation"
        elif idx < 44:
            # Operator flip (>= -> >)
            frd = "Escalate KYC ticket when queue wait >= HOURS 24"
            story = "Escalate KYC ticket when queue wait > HOURS 24"
            uat = "Verify escalation when queue wait > HOURS 24"
            gt = "operator_flip"
        elif idx < 60:
            # Unit/currency drift (AED -> USD)
            frd = "Auto-hold transfer when amount >= AED 100000"
            story = "Auto-hold transfer when amount >= USD 100000"
            uat = "Verify auto-hold when amount >= USD 100000"
            gt = "unit_currency_drift"
        elif idx < 72:
            # Scope drop (mandatory audit log clause removed in story)
            frd = "Log maker-checker ID when amount >= INR 200000 [AUDIT_REQUIRED]"
            story = "Approve transfer when amount >= INR 200000"
            uat = "Verify transfer approval when amount >= INR 200000"
            gt = "scope_drop"
        elif idx < 76:
            # Measurement boundary: ambiguous prose nuance without explicit constraint token
            frd = "Notify compliance officer promptly when transfer >= USD 10000"
            story = "Notify compliance officer by end of week when transfer >= USD 10000"
            uat = "Verify notification when transfer >= USD 10000"
            gt = "unstructured_prose_nuance"
        else:
            frd = "Flag exception when reconciliation delta >= USD 500"
            story = "Flag exception when reconciliation delta >= USD 500"
            uat = "Verify exception flag when reconciliation delta >= USD 500"
            gt = "aligned"
        rows.append(
            {
                "req_id": req_id,
                "story_id": story_id,
                "test_id": test_id,
                "frd": frd,
                "story": story,
                "uat": uat,
                "gt": gt,
            }
        )
    return rows


def verify_llm_clause_draft(frd_text: str, llm_story_text: str) -> dict:
    """Offline Azure OpenAI / Copilot clause verifier catching silent AI drafting drift."""
    if not frd_text.strip() or not llm_story_text.strip():
        raise ValueError("FRD and LLM story text must be non-empty")
    c_frd = parse_constraint(frd_text)
    c_llm = parse_constraint(llm_story_text)
    if c_frd is None or c_llm is None:
        return {"verified": False, "reason": "missing_parseable_constraint"}
    if c_frd["val"] != c_llm["val"]:
        return {"verified": False, "reason": "threshold_mutation"}
    if c_frd["op"] != c_llm["op"]:
        return {"verified": False, "reason": "operator_flip"}
    if c_frd["unit"] != c_llm["unit"]:
        return {"verified": False, "reason": "unit_currency_drift"}
    if "[AUDIT_REQUIRED]" in frd_text and "[AUDIT_REQUIRED]" not in llm_story_text:
        return {"verified": False, "reason": "scope_drop"}
    return {"verified": True, "reason": "aligned"}


def audit_rtm(records: list[dict]) -> dict:
    """Compare ID-link coverage baseline against semantic constraint verification."""
    id_linked = sum(1 for r in records if r["req_id"] and r["story_id"] and r["test_id"])
    true_drifts = 0
    exact = 0
    fp = 0
    prose_missed = 0
    rows = []
    for rec in records:
        verdict = verify_llm_clause_draft(rec["frd"], rec["story"])
        pred = verdict["reason"]
        gt = rec["gt"]
        if gt != "aligned":
            true_drifts += 1
            if pred == gt:
                exact += 1
            if gt == "unstructured_prose_nuance" and pred == "aligned":
                prose_missed += 1
        elif pred != "aligned":
            fp += 1
        if len(rows) < 80:
            rows.append(
                {
                    "req_id": rec["req_id"],
                    "story_id": rec["story_id"],
                    "id_matrix": "100% LINKED",
                    "detected": pred,
                    "gt": gt,
                }
            )
    return {
        "total_requirements": len(records),
        "id_linked_pct": round(id_linked / len(records) * 100, 1),
        "true_drifts": true_drifts,
        "exact_matches": exact,
        "exact_accuracy_pct": round(exact / true_drifts * 100, 1),
        "false_positives": fp,
        "prose_nuance_missed": prose_missed,
        "rows": rows,
    }
