# ADR 004: Local-First Provider

## Context

Hardware inspection can expose sensitive inventory information.

## Decision

Default to local Ollama and provide a deterministic scripted offline provider.

## Consequences

Remote use is explicit, and CI or demos need no model or network.

## Alternatives rejected

Cloud-only or telemetry-enabled defaults would weaken privacy.
