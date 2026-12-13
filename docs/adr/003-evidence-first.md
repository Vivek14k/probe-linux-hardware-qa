# ADR 003: Evidence-First Answers

## Context

Hardware facts must be auditable and hallucinated specifications must not ship silently.

## Decision

Store structured evidence, cite it in answers, and enforce numeric claims with a programmatic check.

## Consequences

Grounding failures can trigger a repair pass or evidence-only fallback.

## Alternatives rejected

Free-form model answers without citations are not sufficient.
