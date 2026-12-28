# ADR-005: Measurement Boundary on Unstructured Prose Nuance

## Status
Accepted

## Context
Four requirements in the 320-item corpus mutate qualitative timing phrases without touching any numeric threshold, operator, unit, or compliance tag (for example changing `"Notify compliance officer promptly"` to `"Notify compliance officer by end of week"` while keeping `>= USD 10000` intact).

## Decision
Do not attempt heuristic sentiment or synonym matching to force 100% synthetic recall. Explicitly leave these 4 unstructured-prose cases unflagged, report the exact 5.3% escape rate (`4 of 76`) in `docs/metrics.json` and `README.md`, and route qualitative wording sign-off to human BA peer review.

## Alternatives Considered
- **Hardcoded keyword blocklist (`promptly` vs. `end of week`):** Overfits the fixture and breaks on unseen banking prose.

## Consequences
- Keeps the false-positive rate at 0 while honestly publishing the structural boundary of deterministic clause parsing.
