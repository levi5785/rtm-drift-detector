<p align="center">
  <img src="docs/banner.svg" alt="rtm-drift-detector hero banner" width="100%">
</p>

<p align="center">
  <a href="https://github.com/levi5785/rtm-drift-detector/actions/workflows/ci.yml"><img src="https://github.com/levi5785/rtm-drift-detector/actions/workflows/ci.yml/badge.svg" alt="CI Status"></a>
  <a href="https://levi5785.github.io/rtm-drift-detector/"><img src="https://img.shields.io/badge/Interactive-Explorer-4B1F6F?style=flat" alt="Interactive Explorer"></a>
  <a href="pyproject.toml"><img src="https://img.shields.io/badge/Python-3.11%20%7C%203.12%20%7C%203.13-3776AB?style=flat" alt="Python 3.11-3.13"></a>
  <a href="docs/metrics.json"><img src="https://img.shields.io/badge/Tests-76%20passing%20(98.2%25%20cov)-10B981?style=flat" alt="76 tests passing, 98.2% coverage"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-64748B?style=flat" alt="MIT License"></a>
</p>

<p align="center">
  <strong>An ID-linked Requirements Traceability Matrix only verifies that every FRD ID maps to a Jira story and UAT test ID, so it structurally cannot detect silent threshold, operator, currency, or audit-scope drift introduced during Agile decomposition or AI-assisted story drafting.</strong>
</p>

## The Structural Impossibility

Four questions this repository answers that a standard Requirements Traceability Matrix (RTM) spreadsheet or Jira-to-Confluence link table cannot:

1. When the RTM reports `100.0%` link coverage across every Functional Requirements Document (FRD) item, how many downstream Jira stories still ship wrong banking controls because a numeric threshold (`$50,000 -> $75,000`) or boundary operator (`>= -> >`) silently mutated?
2. When a Business Analyst uses Microsoft Copilot, ChatGPT Enterprise, or Azure OpenAI to draft user stories from an approved FRD, how often does the assistant silently normalize a regional currency (`AED 100000 -> USD 100000`) or drop a mandatory `[AUDIT_REQUIRED]` compliance tag?
3. When a deterministic clause verifier achieves `0 false positives` on `244 aligned` requirements, what is its real statistical upper false-positive bound (Rule of Three) before an engineering manager treats it as an unattended merge blocker?
4. Which requirement mutations cannot be detected by any deterministic clause grammar at all, and must remain routed to human BA peer review?

## The Uncomfortable Numbers

- **100.0% ID-link coverage hides all 76 semantic drifts:** across **320 requirements**, every FRD ID links cleanly to a Jira story and UAT test ID, yet **23.8%** of the backlog (`76` items) carries a silent control mutation that passes standard RTM sign-off untouched.
- **The semantic verifier itself misses 4 unstructured-prose mutations (5.3% escape rate):** it catches **72 of 76** drifts (**94.7%** exact accuracy, **0 false positives**), blocking **72 drifted AI drafts** before sprint commitment. The remaining 4 cases alter qualitative timing language without modifying any numeric, unit, operator, or compliance token.
- **Zero false positives on 244 aligned requirements is not proof of zero error at enterprise scale:** `244 aligned` clean pairs establish a **0.41%** resolution floor (`1/244`) and a **1.23%** Rule-of-Three upper false-positive bound (`3/244`). Teams scaling to 10,000+ requirements per year should run this verifier in advisory mode alongside periodic human sampling until the sample size tightens that bound.
- **Credibility check:** **76 tests**, **98.2%** line coverage, zero runtime dependencies, zero network calls, and every figure in this README is machine-checked directly against `docs/metrics.json` by `tools/check_numbers.py` in CI.

## Quickstart

Prerequisites: Python 3.11+ (zero external runtime packages required; `PyYAML` is optional for workflow YAML linting).

```bash
git clone https://github.com/levi5785/rtm-drift-detector.git
cd rtm-drift-detector

# 1. Produce the headline baseline vs. semantic verifier table in one command
PYTHONPATH=src python3 -m rtm_drift_detector.cli audit --allow-faults

# 2. Verify a single FRD clause against an AI-drafted Jira story (exits 2 on drift)
PYTHONPATH=src python3 -m rtm_drift_detector.cli verify-clause   --frd "Require dual approval when amount >= USD 50000"   --story "Require dual approval when amount >= USD 75000"

# 3. Verify hygiene, lint, tests, line coverage, and README receipts offline
make verify
```

On Windows Command Prompt (`cmd.exe`) without GNU `make`:

```bat
verify.bat
```

## Claim 1: ID-Link Traceability Reports 100.0% Green While Missing All 76 Semantic Drifts

Traditional RTM governance checks referential integrity (`FRD-ID -> JIRA-ID -> UAT-ID`). Because every drifted Jira story and UAT test still carries a valid foreign key back to its parent FRD, the ID-link baseline detects `0` of `76` injected mutations across all five drift classes (`docs/experiments/exp2_drift_breakdown.json`):

| Drift Class | Injected Count | ID-Link RTM Caught | Semantic Verifier Caught | Example Mutation |
|---|---:|---:|---:|---|
| Numeric Threshold Mutation | 24 | 0 | 24 | `>= USD 50000` -> `>= USD 75000` |
| Boundary Operator Flip | 20 | 0 | 20 | `>= HOURS 24` -> `> HOURS 24` |
| Unit / Currency Drift | 16 | 0 | 16 | `>= AED 100000` -> `>= USD 100000` |
| Audit-Scope Tag Drop | 12 | 0 | 12 | `[AUDIT_REQUIRED]` removed in story |
| Unstructured Prose Nuance | 4 | 0 | 0 | `"promptly"` -> `"by end of week"` |
| **Total Semantic Drifts** | **76** | **0** | **72** | **94.7% exact attribution, 0 FP** |

## Claim 2: Canonical Clause Grammar Catches 72 of 76 Drifts With 0 False Positives

`rtm_drift_detector.engine.parse_constraint` extracts `(operator, unit, float_value)` tuples alongside explicit compliance tags (`[AUDIT_REQUIRED]`), ignoring harmless Agile story rephrasing. Choosing a strict grammar over a loose lexical heuristic carries an explicit trade-off:

| Verification Strategy | What It Buys | What It Costs |
|---|---|---|
| **Canonical Clause Grammar (Chosen)** | **72 of 76** drifts caught (**94.7%**), **0 false positives** on **244 aligned** stories, sub-millisecond offline execution | Misses **4 unstructured-prose** shifts (**5.3%** escape rate) that lack numeric/unit/tag tokens (`ADR-005`) |
| **Loose Keyword / Edit-Distance Diff** | Flags some qualitative wording shifts | High false-positive alert fatigue on normal Agile story rewrites, causing teams to bypass the gate |
| **Live LLM-as-a-Judge** | Flexible prose reading | Non-deterministic, requires network credentials in CI, and shares numeric-blindness with the drafting LLM |

## Claim 3: Offline LLM Drafting Gate Blocks 72 Drifted AI Drafts Before Sprint Commitment

When Business Analysts accelerate story creation using enterprise assistants (Copilot, ChatGPT Enterprise, or Azure OpenAI), the highest-risk failure mode is silent numeric or currency hallucination that reads grammatically fluent in Jira. `verify_llm_clause_draft` enforces deterministic parity between the approved FRD and the AI-generated story offline, blocking **72 drifted AI drafts** before sprint refinement (`docs/experiments/exp3_llm_guard.json`) without calling any external model endpoint.

## The Bugs the Measurement Found

1. **Longest-operator-first regex ordering (`ADR-001`):** Placing `>` before `>=` in the operator alternation silently truncated `>=` into `>` and failed to parse `USD 50000` on every inclusive banking threshold. Ordering multi-character operators (`>=|<=|>|<|=`) first fixed the parser and is now pinned across all 72 clause property tests.
2. **CLI exit-code contract vs. CI smoke-test parity (`ADR-004`):** An early CLI prototype returned exit code `0` unconditionally and lacked `--allow-faults`, which meant CI could not distinguish "audit passed cleanly" (`0`), "audit found drift and blocked release" (`2`), and "invalid input" (`1`). Implementing explicit exit codes and verifying both `audit --allow-faults` (expects `0`) and bare `audit` (expects `2`) directly inside `.github/workflows/ci.yml` locked the contract across Python 3.11, 3.12, and 3.13.

## Architecture

<p align="center">
  <img src="docs/architecture.svg" alt="rtm-drift-detector architecture diagram" width="95%">
</p>

```text
+-----------------------+     +------------------------+     +---------------------------+
| Approved FRD Clauses  | --> | Canonical Clause & Tag | --> | Deterministic Diff Engine |
| + Jira / AI Stories   |     | Parser (Op, Unit, Val) |     | (Threshold/Op/Unit/Scope) |
+-----------------------+     +------------------------+     +-------------+-------------+
                                                                           |
                    +------------------------------------------------------+
                    v                                                      v
    +-------------------------------+                      +-------------------------------+
    | Exit 0: Aligned (244 clean)   |                      | Exit 2: Drift Blocked (72/76) |
    | + 4 Prose Boundary Escalated  |                      | + JSON / Explorer / CI Report |
    +-------------------------------+                      +-------------------------------+
```

## Evidence

- **Baseline vs. Semantic Verifier Chart:**

<p align="center">
  <img src="docs/charts/overview_comparison.png" alt="ID-Link RTM Matrix vs Semantic Verifier comparison chart" width="95%">
</p>

- **Terminal Replay (Captured Stdout):** generated directly from real CLI executions logged in [`docs/evidence/manifest.json`](docs/evidence/manifest.json):

<p align="center">
  <img src="docs/evidence/demo.gif" alt="rtm-drift-detector terminal replay" width="90%">
</p>

- **Interactive Explorer:** open [`https://levi5785.github.io/rtm-drift-detector/`](https://levi5785.github.io/rtm-drift-detector/) (`docs/index.html`, zero external CDN dependencies) to filter individual FRD-to-Jira drift rows and inspect all 5 ADRs.

## The Corpus and Edge Cases

The deterministic corpus (`generate_rtm_corpus`, `320 requirements`) pairs every FRD requirement with a linked Jira story ID (`JIRA-1000..1319`) and UAT test ID (`UAT-2000..2319`):
- **244 aligned** baseline pairs verifying that clean threshold/unit/tag clauses produce **0 false positives**.
- **72 structured drifts** spanning banking dual-approval limits (`USD 50000 -> USD 75000`), KYC escalation SLAs (`>= HOURS 24 -> > HOURS 24`), cross-border auto-hold currency swaps (`AED -> USD`), and dropped compliance tags (`[AUDIT_REQUIRED]`).
- **4 unstructured-prose** boundary cases (`"promptly"` -> `"by end of week"`) intentionally included to measure the honest escape rate (**5.3%**) of deterministic grammar parsing.

## What This Cannot Measure

See [`ADR-005`](docs/adr/ADR-005-unstructured-prose-boundary.md) for the full boundary analysis:
- **Unstructured qualitative wording shifts:** `4 unstructured-prose` cases without numeric, unit, or compliance-tag tokens pass the parser unchanged and require human BA review.
- **Cross-requirement contradictions:** verifying two separate FRD clauses that conflict with each other across different epics is out of scope for single-pair FRD-to-story verification.
- **Live Jira/Confluence API latency or permissions:** this repository runs strictly offline against deterministic fixtures; live webhook throughput is not measured.
- **Enterprise-scale FPR tail:** `0 false positives` over `244 aligned` pairs proves a **0.41%** resolution floor and **1.23%** Rule-of-Three upper FPR, not zero error over tens of thousands of stories.

## Repository Layout, Exit Codes, and Reproduction

```text
rtm-drift-detector/
├── .github/workflows/ci.yml        # Python 3.11 / 3.12 / 3.13 CI matrix + exit-code checks
├── config/policy.json              # Enforcement flags for numeric, operator, currency, scope
├── docs/
│   ├── adr/ADR-001..005.md         # 5 Architecture Decision Records
│   ├── charts/overview_comparison.png
│   ├── evidence/                   # demo.gif + manifest.json (captured CLI stdout)
│   ├── experiments/                # exp1..exp4 JSON outputs + explorer rows
│   ├── index.html                  # Zero-CDN interactive GitHub Pages explorer
│   └── metrics.json                # Machine-checked metrics + README anchor phrases
├── experiments/run_all.py          # Deterministic experiment runner
├── sql/audit_views.sql             # Relational schema for RTM audit persistence
├── src/rtm_drift_detector/         # Core clause parser, verifier engine, and CLI
├── tests/test_properties.py        # 76 unittest property & CLI exit-code tests
└── tools/                          # Hygiene, AST lint, coverage runner, receipt checker
```

| Exit Code | Meaning | When It Happens |
|---:|---|---|
| `0` | Clean / Allowed | Zero drift detected, or `audit --allow-faults` succeeded |
| `1` | Tool / Input Error | Invalid CLI arguments or empty FRD/story input (tool failed to answer) |
| `2` | Semantic Drift Blocked | Drift detected by `audit` or `verify-clause` (tool answered "no") |

Run `make verify` to execute `hygiene`, `lint`, `test`, and `receipts`. `tools/check_numbers.py` matches anchored phrases (such as `"72 of 76"` and `"244 aligned"`) directly in `README.md` rather than bare digits so unrelated numbers cannot accidentally satisfy a check.

## Tech Stack and Architecture Decision Records

| Component | Role in This Project | Why Chosen Here |
|---|---|---|
| **Python 3.11+ (stdlib only)** | Clause parser, verifier engine, CLI, AST coverage | Zero external runtime dependencies guarantees deterministic CI across Python 3.11, 3.12, and 3.13 |
| **Compiled Regex Grammar** | `(operator, unit, value)` + compliance-tag extraction | Sub-millisecond deterministic diffing with zero false positives on clean story rephrasing |
| **SQL Schema (`sql/audit_views.sql`)** | Relational RTM audit table definition | Mirrors Oracle / SQL Server enterprise RTM tracking tables used in banking delivery |
| **GitHub Actions Matrix + Receipts** | Hygiene, AST lint, 76 tests, CLI exit-code check, receipt guard | Prevents silent README number drift and broken CLI flags from ever merging |

1. [ADR-001: Canonical Requirement Clause Grammar](docs/adr/ADR-001-canonical-clause-grammar.md)
2. [ADR-002: Offline LLM Clause-Drafting Verification Gate](docs/adr/ADR-002-llm-draft-verification-gate.md)
3. [ADR-003: Mandatory Audit-Scope Tag Preservation](docs/adr/ADR-003-scope-tag-preservation.md)
4. [ADR-004: Zero-False-Positive Policy on Aligned Requirements](docs/adr/ADR-004-zero-false-positive-rtm.md)
5. [ADR-005: Measurement Boundary on Unstructured Prose Nuance](docs/adr/ADR-005-unstructured-prose-boundary.md)

## The Pivot and Future Work

**Intentional Pivot (Out of Scope in v1):** Live Jira/Azure DevOps write-backs and external Azure OpenAI API calls are intentionally excluded from v1 so every check runs offline and deterministically without tenant credentials. **Trigger condition for v2:** when a delivery team adopts this CLI inside a Jira webhook or Azure DevOps pipeline with sandbox OAuth credentials.

Future v2 milestones:
- Add a Jira REST webhook adapter that validates story edits on transition from *Refinement* to *Ready for Dev* (first metric to watch: false-positive appeal rate per 1,000 stories).
- Extend `CLAUSE_RE` to support multi-clause compound requirements (`AND`/`OR` rules) and date-range cutoffs.
- Add optional semantic-entailment flagging in advisory mode specifically for the 4 qualitative prose boundary patterns.
- Persist historical drift rates per Agile squad into SQLite/PostgreSQL for sprint-over-sprint traceability trends.
