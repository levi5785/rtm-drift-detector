# ADR-001: Canonical Requirement Clause Grammar

## Status
Accepted

## Context
Banking Functional Requirements Documents (FRDs) express control limits as compact rules combining a comparison operator (`>=`, `<=`, `>`, `<`, `=`), a unit or currency (`USD`, `AED`, `INR`, `HOURS`, `DAYS`), and a numeric threshold. When Business Analysts split FRDs into Jira user stories and UAT test scripts, small edits routinely shift thresholds (`50000` to `75000`), flip inclusive bounds (`>=` to `>`), or drop currency units (`AED` to `USD`). Free-text diff tools flag harmless rewording while failing to highlight control-breaking numeric mutations.

## Decision
Parse every FRD and story clause through a single compiled regular expression (`CLAUSE_RE`) that extracts `(operator, unit, float_value)` tuples, matching two-character operators (`>=`, `<=`) strictly before single-character operators (`>`, `<`, `=`).

## Alternatives Considered
- **Token-level edit distance (Levenshtein / Jaccard):** High false-positive rate on legitimate Agile story rephrasing, while giving a tiny distance score to a catastrophic `$50,000 -> $75,000` change.
- **Embedding cosine similarity:** Cannot reliably distinguish `>= USD 50000` from `> USD 50000` or `>= AED 100000` from `>= USD 100000`.

## Consequences
- Zero runtime dependencies and deterministic sub-millisecond execution across all 320 requirements.
- Requires explicit numeric/unit tokens; purely qualitative wording changes are out of scope and bounded in `ADR-005`.
