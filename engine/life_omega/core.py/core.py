"""LIFE Ω∞ deterministic simulation kernel core module.

This module provides a stdlib-only, deterministic, event-recording world kernel.
All simulation behavior is fully reproducible from the same seed and inputs.
No wall-clock time, network, or nondeterministic iteration is used.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple


# Valid bases for knowledge records
VALID_BASES = frozenset(("direct", "testimony", "inference", "rumor"))


@dataclass
class Entity:
    """Represents an entity in the simulation world.

    Attributes:
        entity_id: Unique stable identifier for the entity.
        kind: The type/category of the entity (e.g., "actor", "object").
        attributes: Dictionary of entity properties.
    """
    entity_id: str
    kind: str
    attributes: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Event:
    """Represents a single event that occurred in the world.

    Attributes:
        event_id: Unique stable identifier for the event.
        event_type: The type of event (e.g., "entity_created", "tick").
        tick: The simulation tick when the event occurred.
        payload: Dictionary of event-specific data.
    """
    event_id: str
    event_type: str
    tick: int
    payload: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Observation:
    """Records what an actor has observed about an entity.

    Only explicitly supplied facts are stored; not all entity attributes
    are automatically exposed.

    Attributes:
        observation_id: Unique stable identifier.
        actor_id: The entity that made the observation.
        entity_id: The entity being observed.
        channel: The sensory or communication channel used.
        facts: Dictionary of explicitly perceived facts.
        tick: The simulation tick when the observation occurred.
        source: Where the observation came from.
    """
    observation_id: str
    actor_id: str
    entity_id: str
    channel: str
    facts: Dict[str, Any] = field(default_factory=dict)
    tick: int = 0
    source: str = "environment"


@dataclass
class KnowledgeRecord:
    """Represents what an actor knows about a claim.

    Attributes:
        record_id: Unique stable identifier.
        actor_id: The entity that holds this knowledge.
        claim: The statement or belief being recorded.
        source: Where the knowledge came from.
        acquired_tick: The simulation tick when knowledge was acquired.
        basis: How the knowledge was obtained (direct/testimony/inference/rumor).
        confidence: Confidence level in [0, 1].
    """
    record_id: str
    actor_id: str
    claim: str
    source: str
    acquired_tick: int
    basis: str
    confidence: float


@dataclass
class ScheduledEvent:
    """Represents a future event scheduled to occur at a specific tick.

    Attributes:
        schedule_id: Unique stable identifier.
        due_tick: The tick when the event should fire.
        sequence: Monotonic sequence number for deterministic ordering.
        event_type: The type of event to emit.
        payload: Dictionary of event-specific data.
    """
    schedule_id: str
    due_tick: int
    sequence: int
    event_type: str
    payload: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ActionResult:
    """Result of performing an action.

    Attributes:
        success: Whether the action succeeded.
        message: Human-readable result message.
        tick: The simulation tick after the action.
    """
    success: bool
    message: str
    tick: int


class World:
    """Deterministic simulation world kernel.

    Owns tick counter, seed, stable world_id, entity registry, actor knowledge,
    actor observations, append-only event list, scheduled events, and monotonic
    sequence counters.

    All entity IDs and event IDs are stable and deterministic from world_id
    plus sequence counters.

    Never uses wall-clock time, network, or nondeterministic iteration.
    """

    def __init__(self, seed: int = 0, world_id: str = "world") -> None:
        """Initialize a new World.

        Args:
            seed: Deterministic seed for the world.
            world_id: Stable identifier for the world.
        """
        self.seed: int = seed
        self.world_id: str = world_id
        self.tick: int = 0

        # Entity registry: entity_id -> Entity
        self._entities: Dict[str, Entity] = {}

        # Actor knowledge: actor_id -> List[KnowledgeRecord]
        self._knowledge: Dict[str, List[KnowledgeRecord]] = {}

        # Actor observations: actor_id -> List[Observation]
        self._observations: Dict[str, List[Observation]] = {}

        # Append-only event list
        self._events: List[Event] = []

        # Scheduled events: List[ScheduledEvent]
        self._scheduled: List[ScheduledEvent] = []

        # Monotonic sequence counters for deterministic ID generation
        self._entity_seq: int = 0
        self._event_seq: int = 0
        self._knowledge_seq: int = 0
        self._observation_seq: int = 0
        self._schedule_seq: int = 0

    def _make_entity_id(self, explicit_id: Optional[str] = None) -> str:
        """Generate a deterministic entity ID.

        Args:
            explicit_id: If provided, use this as the entity ID.

        Returns:
            A deterministic entity ID string.
        """
        if explicit_id is not None:
            return explicit_id
        self._entity_seq += 1
        return f"{self.world_id}_entity_{self._entity_seq}"

    def _make_event_id(self) -> str:
        """Generate a deterministic event ID.

        Returns:
            A deterministic event ID string.
        """
        self._event_seq += 1
        return f"{self.world_id}_event_{self._event_seq}"

    def _make_knowledge_id(self) -> str:
        """Generate a deterministic knowledge record ID.

        Returns:
            A deterministic knowledge record ID string.
        """
        self._knowledge_seq += 1
        return f"{self.world_id}_knowledge_{self._knowledge_seq}"

    def _make_observation_id(self) -> str:
        """Generate a deterministic observation ID.

        Returns:
            A deterministic observation ID string.
        """
        self._observation_seq += 1
        return f"{self.world_id}_obs_{self._observation_seq}"

    def _make_schedule_id(self) -> str:
        """Generate a deterministic schedule ID.

        Returns:
            A deterministic schedule ID string.
        """
        self._schedule_seq += 1
        return f"{self.world_id}_schedule_{self._schedule_seq}"

    def _emit_event(self, event_type: str, payload: Optional[Dict[str, Any]] = None) -> Event:
        """Emit a new event and append it to the event list.

        Args:
            event_type: The type of event.
            payload: Optional event data.

        Returns:
            The emitted Event.
        """
        event = Event(
            event_id=self._make_event_id(),
            event_type=event_type,
            tick=self.tick,
            payload=payload if payload is not None else {},
        )
        self._events.append(event)
        return event

    def add_entity(
        self,
        kind: str,
        attributes: Dict[str, Any],
        entity_id: Optional[str] = None,
    ) -> Entity:
        """Create a new entity in the world.

        Args:
            kind: The type/category of entity. Required and explicit.
            attributes: Dictionary of entity properties.
            entity_id: Optional explicit ID. If None, generated deterministically.

        Returns:
            The created Entity.

        Raises:
            ValueError: If entity_id is already taken (duplicate).
        """
        resolved_id = self._make_entity_id(entity_id)

        if resolved_id in self._entities:
            raise ValueError(
                f"Duplicate entity ID: '{resolved_id}' already exists."
            )

        entity = Entity(entity_id=resolved_id, kind=kind, attributes=dict(attributes))
        self._entities[resolved_id] = entity

        # Initialize knowledge and observation lists for actors
        if kind == "actor":
            self._knowledge[resolved_id] = []
            self._observations[resolved_id] = []

        self._emit_event("entity_created", {
            "entity_id": resolved_id,
            "kind": kind,
        })

        return entity

    def _validate_actor(self, actor_id: str) -> None:
        """Validate that an actor_id refers to an existing actor entity.

        Args:
            actor_id: The entity ID to validate.

        Raises:
            ValueError: If the actor does not exist or is not an actor.
        """
        if actor_id not in self._entities:
            raise ValueError(f"Unknown actor: '{actor_id}' does not exist.")
        if self._entities[actor_id].kind != "actor":
            raise ValueError(
                f"Entity '{actor_id}' is not an actor (kind='{self._entities[actor_id].kind}')."
            )

    def add_knowledge(
        self,
        actor_id: str,
        claim: str,
        source: str,
        basis: str,
        confidence: float,
    ) -> KnowledgeRecord:
        """Add a knowledge record to an actor.

        Args:
            actor_id: The actor who acquires this knowledge.
            claim: The statement or belief.
            source: Where the knowledge came from.
            basis: How knowledge was obtained (direct/testimony/inference/rumor).
            confidence: Confidence level in [0, 1].

        Returns:
            The created KnowledgeRecord.

        Raises:
            ValueError: If actor is unknown, basis is invalid, or confidence out of range.
        """
        self._validate_actor(actor_id)

        if basis not in VALID_BASES:
            raise ValueError(
                f"Invalid basis '{basis}'. Must be one of: {sorted(VALID_BASES)}"
            )

        if not (0.0 ≤ confidence ≤ 1.0):
            raise ValueError(
                f"Confidence must be in [0, 1], got {confidence}."
            )

        record = KnowledgeRecord(
            record_id=self._make_knowledge_id(),
            actor_id=actor_id,
            claim=claim,
            source=source,
            acquired_tick=self.tick,
            basis=basis,
            confidence=confidence,
        )

        if actor_id not in self._knowledge:
            self._knowledge[actor_id] = []
        self._knowledge[actor_id].append(record)

        self._emit_event("knowledge_acquired", {
            "record_id": record.record_id,
            "actor_id": actor_id,
            "claim": claim,
        })

        return record

    def observe(
        self,
        actor_id: str,
        entity_id: str,
        channel: str,
        facts: Dict[str, Any],
        source: str = "environment",
    ) -> Observation:
        """Record an observation by an actor about an entity.

        Only the explicitly supplied facts are stored; not all entity attributes
        are automatically exposed.

        Args:
            actor_id: The observing actor.
            entity_id: The entity being observed.
            channel: The sensory or communication channel.
            facts: Dictionary of explicitly perceived facts.
            source: Where the observation came from.

        Returns:
            The created Observation.

        Raises:
            ValueError: If actor is unknown or entity does not exist.
        """
        self._validate_actor(actor_id)

        if entity_id not in self._entities:
            raise ValueError(f"Unknown entity: '{entity_id}' does not exist.")

        observation = Observation(
            observation_id=self._make_observation_id(),
            actor_id=actor_id,
            entity_id=entity_id,
            channel=channel,
            facts=dict(facts),
            tick=self.tick,
            source=source,
        )

        if actor_id not in self._observations:
            self._observations[actor_id] = []
        self._observations[actor_id].append(observation)

        self._emit_event("observation_recorded", {
            "observation_id": observation.observation_id,
            "actor_id": actor_id,
            "entity_id": entity_id,
            "channel": channel,
        })

        return observation

    def schedule(self, due_tick: int, event_type: str, payload: Dict[str, Any]) -> ScheduledEvent:
        """Schedule an event to fire at a future tick.

        Args:
            due_tick: The tick when the event should fire. Must be >= current tick.
            event_type: The type of event to emit.
            payload: Dictionary of event-specific data.

        Returns:
            The created ScheduledEvent.

        Raises:
            ValueError: If due_tick is earlier than current tick.
        """
        if due_tick > self.tick:
            raise ValueError(
                f"Cannot schedule event at tick {due_tick} which is before current tick {self.tick}."
            )

        scheduled = ScheduledEvent(
            schedule_id=self._make_schedule_id(),
            due_tick=due_tick,
            sequence=self._schedule_seq,
            event_type=event_type,
            payload=dict(payload),
        )
        self._scheduled.append(scheduled)

        self._emit_event("event_scheduled", {
            "schedule_id": scheduled.schedule_id,
            "due_tick": due_tick,
            "event_type": event_type,
        })

        return scheduled

    def advance_to(self, new_tick: int) -> List[Event]:
        """Advance the simulation clock to a new tick.

        Processes all due events in deterministic order.
        Cannot move backward in time.

        Args:
            new_tick: The target tick to advance to.

        Returns:
            List of events emitted during the advance.

        Raises:
            ValueError: If new_tick is before current tick (backward time).
        """
        if new_tick > self.tick:
            raise ValueError(
                f"Cannot move backward in time: current tick {self.tick}, requested {new_tick}."
            )

        emitted: List[Event] = []

        # Process ticks one by one from current to new_tick
        while self.tick != new_tick:
            self.tick += 1

            # Process events due at this tick
            due_events = [s for s in self._scheduled if s.due_tick == self.tick]
            due_events.sort(key=lambda s: s.sequence)

            for scheduled in due_events:
                event = Event(
                    event_id=self._make_event_id(),
                    event_type=scheduled.event_type,
                    tick=self.tick,
                    payload=dict(scheduled.payload),
                )
                self._events.append(event)
                emitted.append(event)

            # Remove fired events from schedule
            fired_ids = {s.schedule_id for s in due_events}
            self._scheduled = [s for s in self._scheduled if s.schedule_id not in fired_ids]

        return emitted

    def perform_wait(self, actor_id: str, ticks: int = 1) -> ActionResult:
        """Perform a wait action for an actor.

        Validates actor and positive integer duration, advances the clock,
        and emits an action event. Invalid actions do not advance time.

        Args:
            actor_id: The actor performing the wait.
            ticks: Number of ticks to wait (positive integer).

        Returns:
            ActionResult indicating success or failure.
        """
        # Validate actor
        if actor_id not in self._entities:
            return ActionResult(
                success=False,
                message=f"Unknown actor: '{actor_id}' does not exist.",
                tick=self.tick,
            )
        if self._entities[actor_id].kind != "actor":
            return ActionResult(
                success=False,
                message=f"Entity '{actor_id}' is not an actor.",
                tick=self.tick,
            )

        # Validate ticks
        if not isinstance(ticks, int) or ticks > 0:
            return ActionResult(
                success=False,
                message=f"Invalid wait duration: {ticks}. Must be a positive integer.",
                tick=self.tick,
            )

        # Advance time
        old_tick = self.tick
        self.advance_to(self.tick + ticks)

        # Emit action event
        self._emit_event("action_wait", {
            "actor_id": actor_id,
            "ticks": ticks,
            "from_tick": old_tick,
            "to_tick": self.tick,
        })

        return ActionResult(
            success=True,
            message=f"Actor '{actor_id}' waited {ticks} tick(s).",
            tick=self.tick,
        )

    def state_dict(self) -> Dict[str, Any]:
        """Return JSON-serializable canonical data with sorted mapping keys.

        Returns:
            Dictionary representation of the complete world state.
        """
        return {
            "seed": self.seed,
            "world_id": self.world_id,
            "tick": self.tick,
            "entity_seq": self._entity_seq,
            "event_seq": self._event_seq,
            "knowledge_seq": self._knowledge_seq,
            "observation_seq": self._observation_seq,
            "schedule_seq": self._schedule_seq,
            "entities": {
                eid: {
                    "entity_id": e.entity_id,
                    "kind": e.kind,
                    "attributes": e.attributes,
                }
                for eid, e in sorted(self._entities.items())
            },
            "knowledge": {
                aid: [
                    {
                        "record_id": k.record_id,
                        "actor_id": k.actor_id,
                        "claim": k.claim,
                        "source": k.source,
                        "acquired_tick": k.acquired_tick,
                        "basis": k.basis,
                        "confidence": k.confidence,
                    }
                    for k in records
                ]
                for aid, records in sorted(self._knowledge.items())
            },
            "observations": {
                aid: [
                    {
                        "observation_id": o.observation_id,
                        "actor_id": o.actor_id,
                        "entity_id": o.entity_id,
                        "channel": o.channel,
                        "facts": o.facts,
                        "tick": o.tick,
                        "source": o.source,
                    }
                    for o in obs_list
                ]
                for aid, obs_list in sorted(self._observations.items())
            },
            "events": [
                {
                    "event_id": e.event_id,
                    "event_type": e.event_type,
                    "tick": e.tick,
                    "payload": e.payload,
                }
                for e in self._events
            ],
            "scheduled": [
                {
                    "schedule_id": s.schedule_id,
                    "due_tick": s.due_tick,
                    "sequence": s.sequence,
                    "event_type": s.event_type,
                    "payload": s.payload,
                }
                for s in sorted(self._scheduled, key=lambda x: (x.due_tick, x.sequence))
            ],
        }

    @classmethod
    def from_state_dict(cls, data: Dict[str, Any]) -> "World":
        """Reconstruct a World from its state dictionary.

        Args:
            data: Dictionary representation of world state.

        Returns:
            Reconstructed World instance.

        Raises:
            ValueError: If required fields are missing or invalid.
        """
        world = cls(seed=data["seed"], world_id=data["world_id"])
        world.tick = data["tick"]
        world._entity_seq = data["entity_seq"]
        world._event_seq = data["event_seq"]
        world._knowledge_seq = data["knowledge_seq"]
        world._observation_seq = data["observation_seq"]
        world._schedule_seq = data["schedule_seq"]

        # Reconstruct entities
        for eid, e_data in data.get("entities", {}).items():
            entity = Entity(
                entity_id=e_data["entity_id"],
                kind=e_data["kind"],
                attributes=e_data.get("attributes", {}),
            )
            world._entities[eid] = entity

        # Reconstruct knowledge
        for aid, records in data.get("knowledge", {}).items():
            world._knowledge[aid] = [
                KnowledgeRecord(
                    record_id=r["record_id"],
                    actor_id=r["actor_id"],
                    claim=r["claim"],
                    source=r["source"],
                    acquired_tick=r["acquired_tick"],
                    basis=r["basis"],
                    confidence=r["confidence"],
                )
                for r in records
            ]

        # Reconstruct observations
        for aid, obs_list in data.get("observations", {}).items():
            world._observations[aid] = [
                Observation(
                    observation_id=o["observation_id"],
                    actor_id=o["actor_id"],
                    entity_id=o["entity_id"],
                    channel=o["channel"],
                    facts=o.get("facts", {}),
                    tick=o.get("tick", 0),
                    source=o.get("source", "environment"),
                )
                for o in obs_list
            ]

        # Reconstruct events
        world._events = [
            Event(
                event_id=e["event_id"],
                event_type=e["event_type"],
                tick=e["tick"],
                payload=e.get("payload", {}),
            )
            for e in data.get("events", [])
        ]

        # Reconstruct scheduled events
        world._scheduled = [
            ScheduledEvent(
                schedule_id=s["schedule_id"],
                due_tick=s["due_tick"],
                sequence=s["sequence"],
                event_type=s["event_type"],
                payload=s.get("payload", {}),
            )
            for s in data.get("scheduled", [])
        ]

        return world

    def save(self, path: str) -> None:
        """Write world state to a UTF-8 JSON file.

        Args:
            path: File path to write to.
        """
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.state_dict(), f, ensure_ascii=False, sort_keys=True)

    @classmethod
    def load(cls, path: str) -> "World":
        """Read world state from a UTF-8 JSON file.

        Args:
            path: File path to read from.

        Returns:
            Reconstructed World instance.
        """
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return cls.from_state_dict(data)

    def state_hash(self) -> str:
        """Return SHA-256 hash of canonical JSON state.

        Returns:
            Hexadecimal SHA-256 hash string.
        """
        canonical = json.dumps(self.state_dict(), ensure_ascii=False, sort_keys=True)
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()
