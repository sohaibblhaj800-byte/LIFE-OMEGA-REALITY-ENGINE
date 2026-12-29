"""Regression tests for persisted future-event scheduling."""

import os
import tempfile
import unittest

from engine.life_omega.core import World


class TestScheduledEventPersistence(unittest.TestCase):
    def test_pending_events_survive_save_load_and_keep_order(self):
        world = World(seed=7, world_id="persistence")
        world.schedule(5, "first", {"value": 1})
        world.schedule(5, "second", {"value": 2})

        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "world.json")
            world.save(path)
            restored = World.load(path)

        # A restored world must continue sequence numbering without collisions.
        restored.schedule(7, "third", {"value": 3})
        emitted = restored.advance_to(7)

        self.assertEqual(
            [(event.event_type, event.tick) for event in emitted],
            [("first", 5), ("second", 5), ("third", 7)],
        )
        self.assertEqual(
            [event.payload["value"] for event in emitted],
            [1, 2, 3],
        )
        self.assertEqual(restored._scheduled, [])


if __name__ == "__main__":
    unittest.main()
