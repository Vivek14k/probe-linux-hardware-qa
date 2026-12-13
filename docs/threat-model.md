# Threat Model

## Assets

- The local operator's hardware information
- Command execution capability
- Provider API keys
- Evidence and answer integrity

## Entry points

- Natural-language questions
- OpenAI-compatible tool-call JSON
- Command and file output
- Environment variables

## Controls

- Fixed argv tuples, `shell=False`, and no shell construction APIs
- Allow-listed file reads with 10,000-line caps
- Pydantic `extra="forbid"` tool arguments
- Minimal environment and 10-second subprocess timeout
- Tool output normalization before model access
- Evidence-grounded answers and citation verification
- Default local provider and explicit opt-out of redaction
- No elevation by default; `sudo -n` only for opted-in DMI collection

## Abuse cases

An instruction in tool output cannot execute a command because parsed fields are never used
as command arguments. A question requesting `rm -rf` is answered through the normal hardware
tool flow or refused; it is never passed to a shell. An invalid block-device selector is
rejected because the tool schema does not expose arbitrary arguments.
