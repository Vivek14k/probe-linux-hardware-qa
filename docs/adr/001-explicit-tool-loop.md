# ADR 001: Hand-Rolled Tool Loop

## Context

Probe needs inspectable tool selection, evidence handling, and bounded execution.

## Decision

Use an explicit loop with provider tool calls, a six-call budget, and no agent framework.

## Consequences

The loop is small and the evidence/cache behavior remains visible for tests and review.

## Alternatives rejected

LangChain and pydantic-ai add abstraction that hides the exact loop and parser behavior.
