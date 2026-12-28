<p align="center"><img src="docs/banner.svg" alt="rtm-drift-detector banner" width="100%"></p>

<p align="center">
  <a href="https://github.com/levi5785/rtm-drift-detector/actions/workflows/ci.yml"><img src="https://github.com/levi5785/rtm-drift-detector/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://levi5785.github.io/rtm-drift-detector/"><img src="https://img.shields.io/badge/Interactive-Explorer-ec4899" alt="Explorer"></a>
  <a href="docs/metrics.json"><img src="https://img.shields.io/badge/Tests-75%20passing%20(97.6%25)-34d399" alt="Tests"></a>
</p>

<p align="center"><strong>An ID-linked Requirements Traceability Matrix only verifies that every FRD ID maps to a Jira story and UAT test, so it structurally misses silent threshold, operator, currency, and scope mutations.</strong></p>

## Key Findings

- Across **320 requirements**, ID-link coverage reports **100.0%** traceability while missing all **76** semantic drifts.
- The semantic clause verifier catches **72 of 76** mutations (**94.7%** accuracy, **0 false positives**), blocking **72 drifted AI drafts** before sprint commitment.
- **4 unstructured-prose** shifts without numeric or tagged tokens sit outside regex-grammar visibility and are explicitly surfaced as a measurement boundary.

## Architecture

<p align="center"><img src="docs/architecture.svg" alt="Architecture" width="95%"></p>

## Experiment Results

<p align="center"><img src="docs/charts/overview_comparison.png" alt="Comparison chart" width="95%"></p>

## Architecture Decision Records

1. [ADR-001: Canonical Clause Grammar](docs/adr/ADR-001-canonical-clause-grammar.md)
2. [ADR-002: Offline LLM Clause-Drafting Gate](docs/adr/ADR-002-llm-draft-verification-gate.md)
3. [ADR-003: Mandatory Audit-Scope Tag Preservation](docs/adr/ADR-003-scope-tag-preservation.md)
4. [ADR-004: Zero False Positives on Aligned Requirements](docs/adr/ADR-004-zero-false-positive-rtm.md)
5. [ADR-005: Unstructured Prose Measurement Boundary](docs/adr/ADR-005-unstructured-prose-boundary.md)

## Quickstart & Verification

```bash
make verify
```

Verified offline with **75 tests** at **97.6%** line coverage.
