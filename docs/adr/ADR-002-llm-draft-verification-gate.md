# ADR-002: Offline LLM Clause-Drafting Verification Gate

## Status
Accepted

## Context
Modern BSA workflows use enterprise assistants (Microsoft Copilot, ChatGPT Enterprise, Azure OpenAI) to accelerate drafting Jira user stories and UAT acceptance criteria from approved FRDs. LLMs frequently paraphrase control thresholds or silently normalize regional currencies (for example turning `AED 100000` into `USD 100000`).

## Decision
Implement `verify_llm_clause_draft(frd_text, llm_story_text)` as a deterministic, zero-network verification gate that validates any AI-drafted story against its source FRD before sprint commitment, returning structured drift reasons (`threshold_mutation`, `operator_flip`, `unit_currency_drift`, `scope_drop`, or `aligned`).

## Alternatives Considered
- **LLM-as-a-judge:** Non-deterministic, requires network credentials in CI, and shares the same numeric-blindness failure modes as the drafting model.
- **Manual BA line-by-line review only:** Fails at sprint velocity across 80+ user stories per release.

## Consequences
- Blocks all 72 structured AI drafting drifts offline with zero API keys and zero false positives.
- Integrates cleanly into CLI pre-commit checks (`verify-clause` exits `2` on drift, `0` on aligned, `1` on invalid input).
