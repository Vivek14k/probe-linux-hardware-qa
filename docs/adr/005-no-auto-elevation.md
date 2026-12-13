# ADR 005: No Automatic Elevation

## Context

DMI memory slot data may require elevated access.

## Decision

Never elevate automatically. Support opt-in `sudo -n`; document `sudo -E probe ask`.

## Consequences

Password prompts and GUI privilege dialogs are avoided.

## Alternatives rejected

Automatic sudo or pkexec can obscure consent and hang in a CLI.
