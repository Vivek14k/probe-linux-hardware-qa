# ADR 002: Fixed Argv and File Allowlist

## Context

Hardware questions must never become arbitrary command execution.

## Decision

All commands use exact argv tuples with `shell=False`; file access uses explicit allowlists.

## Consequences

Tool output is portable and prompt-injection payloads cannot alter the command line.

## Alternatives rejected

Shell strings, interpolated commands, and unrestricted file reads are not acceptable.
