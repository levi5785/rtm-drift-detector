# ADR-003: Mandatory Audit-Scope Tag Preservation

## Status
Accepted

## Context
During Agile decomposition, regulatory non-functional requirements such as maker-checker audit logging (`[AUDIT_REQUIRED]`) are often dropped when a parent FRD is split into developer-facing stories, even though the numeric threshold remains identical.

## Decision
Enforce explicit tag preservation in `verify_llm_clause_draft`: any compliance tag present in the canonical FRD must appear verbatim in the downstream story, otherwise the pair is classified as `scope_drop`.

## Alternatives Considered
- **Jira label inheritance:** Labels live outside story acceptance criteria and are frequently cleared during backlog triage.

## Consequences
- Catches all 12 injected `scope_drop` cases with 0 false positives on aligned stories.
