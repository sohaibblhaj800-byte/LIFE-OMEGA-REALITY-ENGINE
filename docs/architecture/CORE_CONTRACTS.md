# Core Contracts — Draft 0.1

## World state versus observation
World state is authoritative and may contain hidden facts. An observation is timestamped and actor-specific. Normal narration may use only observations and permitted public context. Debug inspection is separate.

## Entity identity
Every persistent entity has a stable ID, type, creation event, lifecycle state, and version. IDs are never reused.

## Time
Simulation time advances in explicit ticks. Every state-changing event records its tick and deterministic ordering key. No subsystem advances time silently.

## Events and causality
Events are append-only and record event ID, tick, initiator, cause, affected entities, preconditions, changes, provenance, and visibility. Corrections use compensating events, not silent history edits.

## Actor knowledge
Knowledge belongs to an actor, not the narrator. Every item records source, acquisition time, confidence, and whether it is direct observation, testimony, inference, or rumor.

## Action lifecycle
Request -> validation -> cost/time reservation -> resolution -> event emission -> observation delivery -> delayed consequence scheduling. Failed attempts may consume time/resources when justified by world rules.

## Determinism
Same initial state, seed, ordered inputs, and engine version must produce the same event sequence and final state.

## Persistence
Snapshots are versioned. Event logs after a snapshot replay in order. Loading validates schema, referential integrity, and checksums.

## Narrative boundary
Narrative is a projection of known observations. It cannot create money, objects, relationships, facts, memories, or outcomes.

## Status labels
DESIGN = documented only. IMPLEMENTED = code exists. TESTED = relevant automated tests executed successfully. BLOCKED = dependency/evidence missing.
