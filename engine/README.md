# LIFE Ω∞ Core — Prototype

Status: IMPLEMENTED prototype; 7 unit tests passed locally in Python 3.11-compatible environment on 2026-12-29. This is not a complete life simulator.

Run from repository root:
```bash
PYTHONPATH=engine python -m unittest discover -s tests -v
```

Implemented: integer tick, actors/places/items, event records, actor-specific knowledge/observations, wait/move/take/drop/talk/inspect, deterministic scheduled-event ordering, JSON save/load, SHA-256 integrity, read-only scene output.

Known limitations: NPC behavior is a single scheduled observation check, not a planner. RNG state is persisted but not yet used for decision-making. Event replay from genesis, save migrations, concurrent action resolution, physiology, social relationships, institutions, and domain systems are not implemented. Long-running simulation correctness has not been validated.
