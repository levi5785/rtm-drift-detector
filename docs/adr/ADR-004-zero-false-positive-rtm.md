# ADR-004: Zero-False-Positive Policy on Aligned Requirements

## Status
Accepted

## Context
Release-readiness gates that trigger false alarms on clean requirements are quickly ignored or disabled by Agile teams.

## Decision
Calibrate the canonical grammar and scope-tag verifier to hold 0 false positives across all 244 aligned FRD-to-story pairs in the corpus, and expose `--allow-faults` on the CLI so reporting pipelines can inspect drifts without conflating audit findings (`exit 2`) with tool crashes (`exit 1`).

## Alternatives Considered
- **Strict string equality between FRD and Jira story:** Triggers false positives on every normal Agile story rewrite.

## Consequences
- Achieves 0 false positives across 244 aligned requirements (0.41% resolution floor, 1.23% Rule-of-Three upper FPR).
