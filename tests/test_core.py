"""Tests for the LIFE Omega deterministic simulation kernel."""

import os
import tempfile
import unittest

from engine.life_omega.core import World


class TestDeterminismAndOrdering(unittest.TestCase):
    """Test deterministic IDs and event ordering."""

    def test_deterministic_ids_and_event_ordering(self):
        """Two worlds with identical seed/inputs produce identical IDs and events."""
        w1 = World(seed=42, world_id="test")
        w2 = World(seed=42, world_id="test")

        a1 = w1.add_entity("actor", {"name": "Alice"}, entity_id="alice")
        a2 = w2.add_entity("actor", {"name": "Alice"}, entity_id="alice")

        self.assertEqual(a1.entity_id, a2.entity_id)

        e1 = w1.add_entity("object", {"color": "red"}, entity_id="obj1")
        e2 = w2.add_entity("object", {"color": "red"}, entity_id="obj1")

        self.assertEqual(e1.entity_id, e2.entity_id)

        # Events should be identical
        self.assertEqual(len(w1._events), len(w2._events))
        for ev1, ev2 in zip(w1._events, w2._events):
            self.assertEqual(ev1.event_id, ev2.event_id)
            self.assertEqual(ev1.event_type, ev2.event_type)
            self.assertEqual(ev1.tick, ev2.tick)


class TestBackwardTime(unittest.TestCase):
    """Test that backward time is rejected."""

    def test_backward_time_rejected(self):
        """advance_to cannot move backward in time."""
        w = World(seed=0, world_id="test")
        w.advance_to(10)
        with self.assertRaises(ValueError):
            w.advance_to(5)


class TestIntegerTickValidation(unittest.TestCase):
    """Discrete simulation time must reject floats and booleans."""

    def test_advance_to_rejects_non_integer_targets_without_mutation(self):
        for target in (1.5, True, False):
            world = World(seed=0, world_id="tick_validation")
            with self.subTest(target=target):
                with self.assertRaises(ValueError):
                    world.advance_to(target)
                self.assertEqual(world.tick, 0)
                self.assertEqual(world._events, [])

    def test_schedule_rejects_non_integer_due_ticks_without_mutation(self):
        for due_tick in (1.5, True, False):
            world = World(seed=0, world_id="tick_validation")
            with self.subTest(due_tick=due_tick):
                with self.assertRaises(ValueError):
                    world.schedule(due_tick, "invalid", {})
                self.assertEqual(world._schedule_seq, 0)
                self.assertEqual(world._scheduled, [])
                self.assertEqual(world._events, [])

    def test_wait_rejects_boolean_duration_without_advancing(self):
        world = World(seed=0, world_id="tick_validation")
        world.add_entity("actor", {"name": "Test"}, entity_id="actor")
        result = world.perform_wait("actor", ticks=True)
        self.assertFalse(result.success)
        self.assertEqual(world.tick, 0)


class TestInvalidWait(unittest.TestCase):
    """Test that invalid wait actions do not advance time."""

    def test_invalid_wait_duration_does_not_advance_time(self):
        """Invalid wait duration (zero or negative) does not advance time."""
        w = World(seed=0, world_id="test")
        w.add_entity("actor", {"name": "Bob"}, entity_id="bob")

        result = w.perform_wait("bob", ticks=0)
        self.assertFalse(result.success)
        self.assertEqual(w.tick, 0)

        result = w.perform_wait("bob", ticks=-1)
        self.assertFalse(result.success)
        self.assertEqual(w.tick, 0)

    def test_unknown_actor_does_not_advance_time(self):
        """Unknown actor does not advance time."""
        w = World(seed=0, world_id="test")

        result = w.perform_wait("nonexistent", ticks=5)
        self.assertFalse(result.success)
        self.assertEqual(w.tick, 0)


class TestActorKnowledge(unittest.TestCase):
    """Test that actor-specific knowledge does not leak."""

    def test_knowledge_does_not_leak_to_another_actor(self):
        """Knowledge added to one actor is not visible to another."""
        w = World(seed=0, world_id="test")
        w.add_entity("actor", {"name": "Alice"}, entity_id="alice")
        w.add_entity("actor", {"name": "Bob"}, entity_id="bob")

        w.add_knowledge("alice", "The sky is blue", "observation", "direct", 0.9)

        # Alice has knowledge
        self.assertEqual(len(w._knowledge["alice"]), 1)
        # Bob does not
        self.assertEqual(len(w._knowledge.get("bob", [])), 0)


class TestObservation(unittest.TestCase):
    """Test that observations store only explicitly supplied facts."""

    def test_observation_stores_only_explicit_facts(self):
        """Observation does not auto-expose hidden entity attributes."""
        w = World(seed=0, world_id="test")
        w.add_entity("actor", {"name": "Alice"}, entity_id="alice")
        w.add_entity("object", {"color": "red", "hidden_attr": "secret"}, entity_id="obj1")

        # Only "color" is explicitly observed
        obs = w.observe("alice", "obj1", "visual", {"color": "red"})

        # The observation should only have the explicitly supplied fact
        self.assertIn("color", obs.facts)
        self.assertNotIn("hidden_attr", obs.facts)
        self.assertEqual(obs.facts["color"], "red")


class TestScheduledEvents(unittest.TestCase):
    """Test that scheduled events fire in deterministic order."""

    def test_scheduled_events_fire_in_order(self):
        """Scheduled events fire in (due_tick, sequence) order."""
        w = World(seed=0, world_id="test")

        # Schedule events out of order
        w.schedule(due_tick=5, event_type="event_c", payload={})
        w.schedule(due_tick=3, event_type="event_a", payload={})
        w.schedule(due_tick=3, event_type="event_b", payload={})

        # Advance to tick 5
        events = w.advance_to(5)

        # Filter for our scheduled events
        scheduled_events = [e for e in events if e.event_type.startswith("event_")]

        # Should fire in order: event_a (tick 3, seq 1), event_b (tick 3, seq 2), event_c (tick 5)
        self.assertEqual(len(scheduled_events), 3)
        self.assertEqual(scheduled_events[0].event_type, "event_a")
        self.assertEqual(scheduled_events[0].tick, 3)
        self.assertEqual(scheduled_events[1].event_type, "event_b")
        self.assertEqual(scheduled_events[1].tick, 3)
        self.assertEqual(scheduled_events[2].event_type, "event_c")
        self.assertEqual(scheduled_events[2].tick, 5)


class TestScheduleAcceptance(unittest.TestCase):
    """Test that schedule() accepts future ticks and rejects current/past."""

    def test_future_schedule_accepted(self):
        """schedule() accepts a strictly future due_tick."""
        w = World(seed=0, world_id="test")
        # Should not raise - tick 5 is in the future (current tick is 0)
        scheduled = w.schedule(due_tick=5, event_type="test_event", payload={})
        self.assertEqual(scheduled.due_tick, 5)
        self.assertEqual(len(w._scheduled), 1)

    def test_current_tick_schedule_rejected(self):
        """schedule() rejects due_tick equal to current tick."""
        w = World(seed=0, world_id="test")
        with self.assertRaises(ValueError):
            w.schedule(due_tick=0, event_type="test_event", payload={})

    def test_past_tick_schedule_rejected(self):
        """schedule() rejects due_tick in the past."""
        w = World(seed=0, world_id="test")
        w.advance_to(10)
        with self.assertRaises(ValueError):
            w.schedule(due_tick=5, event_type="test_event", payload={})


class TestForwardAdvancement(unittest.TestCase):
    """Test that advance_to() allows forward time movement."""

    def test_forward_advancement(self):
        """advance_to() allows moving forward in time."""
        w = World(seed=0, world_id="test")
        w.advance_to(10)
        self.assertEqual(w.tick, 10)

    def test_same_tick_noop(self):
        """advance_to() with same tick is a no-op."""
        w = World(seed=0, world_id="test")
        w.advance_to(5)
        events = w.advance_to(5)  # Should not raise
        self.assertEqual(w.tick, 5)
        self.assertEqual(events, [])


class TestScheduleSequenceAndIDs(unittest.TestCase):
    """Test that schedule IDs and sequences are unique and monotonic."""

    def test_unique_schedule_ids_and_sequences(self):
        """Each scheduled event gets a unique ID and sequence number."""
        w = World(seed=0, world_id="test")

        s1 = w.schedule(due_tick=5, event_type="event_a", payload={})
        s2 = w.schedule(due_tick=10, event_type="event_b", payload={})
        s3 = w.schedule(due_tick=15, event_type="event_c", payload={})

        # IDs should be unique
        ids = {s1.schedule_id, s2.schedule_id, s3.schedule_id}
        self.assertEqual(len(ids), 3)

        # Sequences should be unique and monotonically increasing
        self.assertLess(s1.sequence, s2.sequence)
        self.assertLess(s2.sequence, s3.sequence)


class TestSaveLoad(unittest.TestCase):
    """Test save/load round-trip preserves state hash."""

    def test_save_load_preserves_state_hash(self):
        """Save/load round-trip preserves the state hash."""
        w = World(seed=123, world_id="persist_test")
        w.add_entity("actor", {"name": "Test"}, entity_id="actor1")
        w.add_knowledge("actor1", "test claim", "source", "direct", 0.8)
        w.advance_to(5)

        original_hash = w.state_hash()

        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, "world_state.json")
            w.save(path)

            w2 = World.load(path)
            self.assertEqual(w2.state_hash(), original_hash)


class TestDuplicateEntity(unittest.TestCase):
    """Test that duplicate entity IDs are rejected."""

    def test_duplicate_entity_ids_rejected(self):
        """Duplicate entity IDs raise ValueError."""
        w = World(seed=0, world_id="test")
        w.add_entity("actor", {"name": "Alice"}, entity_id="alice")

        with self.assertRaises(ValueError):
            w.add_entity("actor", {"name": "Alice Clone"}, entity_id="alice")


if __name__ == "__main__":
    unittest.main()
