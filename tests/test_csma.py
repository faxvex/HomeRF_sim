import random
import unittest

from homerf_sim.csma import CsmaController, CW_MIN, CW_MAX
from homerf_sim.node import make_data_node


class TestCsmaController(unittest.TestCase):
    def test_single_contender_always_succeeds(self):
        ctrl = CsmaController(minislots=8, rng=random.Random(1))
        node = make_data_node("D1", pending_frames=1)
        result = ctrl.run_contention_period([node])
        self.assertEqual(result.successful, ["D1"])
        self.assertEqual(result.collided, [])

    def test_nodes_without_pending_frames_do_not_contend(self):
        ctrl = CsmaController(minislots=8, rng=random.Random(1))
        idle = make_data_node("D1", pending_frames=0)
        result = ctrl.run_contention_period([idle])
        self.assertEqual(result.successful, [])
        self.assertEqual(result.collided, [])
        self.assertEqual(result.slot_of, {})

    def test_collision_doubles_contention_window(self):
        # minislots=1 гарантирует коллизию двух узлов в одном минислоте
        ctrl = CsmaController(minislots=1, rng=random.Random(1))
        a = make_data_node("A", pending_frames=1)
        b = make_data_node("B", pending_frames=1)
        result = ctrl.run_contention_period([a, b])
        self.assertEqual(sorted(result.collided), ["A", "B"])
        self.assertEqual(ctrl.cw_of("A"), CW_MIN * 2)
        self.assertEqual(ctrl.cw_of("B"), CW_MIN * 2)

    def test_success_resets_contention_window(self):
        ctrl = CsmaController(minislots=1, rng=random.Random(1))
        a = make_data_node("A", pending_frames=1)
        ctrl._cw["A"] = 16  # симулируем накопленный backoff
        result = ctrl.run_contention_period([a])
        self.assertEqual(result.successful, ["A"])
        self.assertEqual(ctrl.cw_of("A"), CW_MIN)

    def test_contention_window_never_exceeds_cw_max(self):
        ctrl = CsmaController(minislots=1, rng=random.Random(1))
        a = make_data_node("A", pending_frames=1)
        b = make_data_node("B", pending_frames=1)
        for _ in range(10):  # много коллизий подряд
            ctrl.run_contention_period([a, b])
        self.assertLessEqual(ctrl.cw_of("A"), CW_MAX)
        self.assertLessEqual(ctrl.cw_of("B"), CW_MAX)

    def test_no_two_nodes_assigned_same_slot_without_collision(self):
        ctrl = CsmaController(minislots=16, rng=random.Random(2))
        nodes = [make_data_node(f"D{i}", pending_frames=1) for i in range(4)]
        result = ctrl.run_contention_period(nodes)
        chosen_by_successful = [result.slot_of[n] for n in result.successful]
        self.assertEqual(len(chosen_by_successful), len(set(chosen_by_successful)))


if __name__ == "__main__":
    unittest.main()
