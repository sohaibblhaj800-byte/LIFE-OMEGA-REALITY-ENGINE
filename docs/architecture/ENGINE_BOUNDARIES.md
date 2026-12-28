# Engine Boundaries — Draft 0.1

Proposed modules:
- clock: tick advancement and scheduling.
- ids: stable entity/event identifiers.
- state: canonical world state and validation.
- registry: entity lookup and lifecycle.
- events: append-only event records and deterministic ordering.
- actions: action validation and resolution.
- knowledge: actor-specific knowledge and provenance.
- perception: sensory observations and communication.
- systems: domain-specific state transitions.
- persistence: snapshots, replay, migrations, checksums.
- narration: read-only projection from observations to text.

Domain systems may depend on core contracts. Core modules must not depend on narrative text or any one domain system. Narration must be read-only.

First vertical slice: two actors with different knowledge, one place, one movable object, clock, small action set, scheduled autonomous action, event log, save/load, deterministic replay. Complete only when identical seed and inputs yield identical event log and state hash.
