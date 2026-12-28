# LIFE Ω∞ — Master Roadmap

## Mission
Build a persistent, text-first life simulation where prose is generated from explicit world state and causal history. The simulation must feel lived-in without granting omniscience or narrative immunity.

## Phase 0 — Repository discipline
- [x] Create private repository.
- [ ] Transfer and checksum all prior specifications.
- [ ] Establish contribution, versioning, and test conventions.

## Phase 1 — Deterministic kernel
- [ ] Canonical world state schema.
- [ ] Integer/fixed-step simulation clock.
- [ ] Deterministic event ordering and seeded randomness.
- [ ] Stable entity IDs and lifecycle registry.
- [ ] Append-only event log.
- [ ] Invariant checks and reproducible fixtures.

## Phase 2 — Knowledge and perception
- [ ] Separate world facts from observations.
- [ ] Actor knowledge with provenance and confidence.
- [ ] Sight, hearing, communication, inference, and misinformation.
- [ ] Prevent narration from exposing hidden state.

## Phase 3 — Actions and consequences
- [ ] Request, validation, cost, resolution, and result contracts.
- [ ] Time/resource costs and interruption.
- [ ] Delayed consequences and causal links.
- [ ] Concurrent autonomous actor agendas.

## Phase 4 — Persistence
- [ ] Versioned save schema.
- [ ] Snapshot plus event-log recovery.
- [ ] Migration and corruption detection.
- [ ] Deterministic replay verification.

## Phase 5 — Domain systems
- [ ] Economy and household finances.
- [ ] Employment, professions, and institutions.
- [ ] Law, rights, safety, and justice.
- [ ] Health, care, and emergency institutions.
- [ ] Housing, transport, education, relationships, and public services.

## Phase 6 — Textual lived reality
- [ ] Body needs, fatigue, sensory input, and spatial continuity.
- [ ] Dialogue grounded in actor knowledge and context.
- [ ] Relationships change through time, events, boundaries, and trust.
- [ ] Scene renderer exposes only perceivable information.

## Phase 7 — Quality and scale
- [ ] Property-based invariant tests.
- [ ] Long-horizon simulation tests.
- [ ] Performance profiling.
- [ ] Save compatibility and migration tests.
- [ ] Adversarial tests for omniscient narration and causal violations.

## Immediate priority
Implement the deterministic kernel before adding more domain prose. A small verified engine is more valuable than a huge unexecutable specification.
