# ADR 006: Golden Fixtures and Direct Parsing

## Context

The implementation must demonstrate a real parser layer across Linux distributions.

## Decision

Use JSON-first parsers where supported, field fallbacks, and golden fixtures. Do not use psutil,
py-cpuinfo, GPUtil, or distro.

## Consequences

Parser behavior is testable without relying on the development machine.

## Alternatives rejected

Hardware libraries hide the portability and normalization work.
