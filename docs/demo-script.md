# Demo Script

1. Start the scripted offline mode:
   `uv run probe chat --offline --provider scripted`
2. Ask: `How much RAM do I have, and can I upgrade?`
3. Point out the source and root-gating state in the evidence trace.
4. Ask: `And what about the GPU?`
5. Point out that the follow-up reuses the session cache when the tool was already collected.
6. Ask: `Is my SSD NVMe?`
7. Request JSON: `uv run probe ask "How much RAM do I have?" --json`
8. Show that answer citations map to exact evidence records.
