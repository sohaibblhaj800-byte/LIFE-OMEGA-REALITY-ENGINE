# Contributing
- Preserve causality and actor-specific knowledge boundaries.
- Keep authoritative state separate from observations and narration.
- Use deterministic tests for every state transition.
- Never silently mutate event history.
- Document assumptions, limitations, and migration effects.
- Label work DESIGN, IMPLEMENTED, or TESTED.
Workflow: identify invariant; add/update tests; implement smallest coherent change; run tests; record exact results; update changelog; keep commits focused and reversible.
