# LIFE Ω∞ — Reality Simulation Engine

A text-first, persistent, causally consistent life simulation.

## Project status
This private repository is the project workspace. The design baseline is being organized. A specification is not an implemented or tested engine.
- R21 Law, Safety, Rights & Justice: referenced in prior project history; original file not present in current runtime.
- R22 Deep Professional Simulation Library: referenced in prior project history; original file not present in current runtime.
- R23 Health, Care & Emergency Institutions: referenced in prior project history; original file not present in current runtime.
- R24 Dynamic Economy & Lived Reality: local source file verified; repository transfer pending.
- Executable simulation engine: not implemented.
- Automated tests: not implemented.

## Non-negotiable principles
1. The world continues independently of the player.
2. Every actor has bounded knowledge, memory, goals, constraints, and agency.
3. The player receives only information they can perceive or reasonably infer.
4. Time, resources, institutions, relationships, and consequences advance through explicit state changes.
5. No protagonist protection, guaranteed success, arbitrary resource creation, or unexplained transitions.
6. Narrative is an observation layer over world state, never a license to rewrite facts.

## Repository map
- docs/releases/: versioned specifications.
- docs/architecture/: contracts and architecture decisions.
- engine/: deterministic simulation core.
- world/: entities, places, and world state.
- systems/: domain systems.
- save-system/: persistence and recovery.
- tests/: executable tests.

Every feature must be labelled DESIGN, IMPLEMENTED, or TESTED. Never report a test as passed unless it was run.
