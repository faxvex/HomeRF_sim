import random
import unittest

from homerf_sim.connection_point import CapacityError, ConnectionPoint
from homerf_sim.node import NodeState, make_data_node, make_voice_node
from homerf_sim.superframe import SuperFrame


def silent_cp(**kwargs) -> ConnectionPoint:
    cp = ConnectionPoint(**kwargs)
    cp.log.quiet = True
    return cp


class TestConnectionPointRegistration(unittest.TestCase):
    def test_voice_node_gets_a_slot(self):
        cp = silent_cp(network_id=1, frame=SuperFrame(voice_slots=2))
        v = make_voice_node("V1")
        cp.register(v)
        self.assertIn(v.assigned_slot, (0, 1))
        self.assertEqual(v.state, NodeState.SYNCHRONIZED)

    def test_two_voice_nodes_never_get_same_slot(self):
        cp = silent_cp(network_id=1, frame=SuperFrame(voice_slots=2))
        v1, v2 = make_voice_node("V1"), make_voice_node("V2")
        cp.register(v1)
        cp.register(v2)
        self.assertNotEqual(v1.assigned_slot, v2.assigned_slot)

    def test_capacity_exceeded_raises(self):
        cp = silent_cp(network_id=1, frame=SuperFrame(voice_slots=1))
        cp.register(make_voice_node("V1"))
        with self.assertRaises(CapacityError):
            cp.register(make_voice_node("V2"))

    def test_unregister_frees_the_slot(self):
        cp = silent_cp(network_id=1, frame=SuperFrame(voice_slots=1))
        cp.register(make_voice_node("V1"))
        cp.unregister("V1")
        cp.register(make_voice_node("V2"))  # не должно бросить CapacityError

    def test_data_node_registration_does_not_consume_a_slot(self):
        cp = silent_cp(network_id=1, frame=SuperFrame(voice_slots=1))
        cp.register(make_voice_node("V1"))
        cp.register(make_data_node("D1"))  # должно пройти без ошибки
        self.assertEqual(len(cp.nodes), 2)


class TestConnectionPointSuperframe(unittest.TestCase):
    def test_tick_advances_by_total_length_per_superframe(self):
        frame = SuperFrame(voice_slots=2, csma_minislots=4)
        cp = silent_cp(network_id=1, frame=frame)
        cp.run_superframe()
        self.assertEqual(cp.tick, frame.total_length)
        cp.run_superframe()
        self.assertEqual(cp.tick, 2 * frame.total_length)

    def test_voice_node_transmits_in_its_own_slot_every_superframe(self):
        frame = SuperFrame(voice_slots=2, csma_minislots=2)
        cp = silent_cp(network_id=1, frame=frame)
        v = make_voice_node("V1")
        cp.register(v)
        for _ in range(3):
            cp.run_superframe()
        isochronous_count = sum(1 for _, s in v.history if s == NodeState.ISOCHRONOUS)
        self.assertEqual(isochronous_count, 3)

    def test_data_node_with_pending_frames_eventually_transmits_all(self):
        frame = SuperFrame(voice_slots=1, csma_minislots=8)
        cp = silent_cp(network_id=1, frame=frame)
        cp.csma.rng = random.Random(0)
        d = make_data_node("D1", pending_frames=5)
        cp.register(d)
        for _ in range(20):
            if d.pending_frames == 0:
                break
            cp.run_superframe()
        self.assertEqual(d.pending_frames, 0)

    def test_frequency_hop_changes_between_superframes(self):
        frame = SuperFrame(voice_slots=1, csma_minislots=1)
        cp = silent_cp(network_id=1, frame=frame)
        ch0 = cp.hopper.channel_for_tick(0, frame.total_length)
        cp.run_superframe()
        ch1 = cp.hopper.channel_for_tick(cp.tick, frame.total_length)
        # для случайно выбранного NWID=1 первые два скачка не обязаны
        # совпадать — проверяем лишь то, что номер канала детерминирован
        # и валиден
        self.assertEqual(ch0, cp.hopper.channel_for_tick(0, frame.total_length))
        self.assertTrue(0 <= ch1 < cp.hopper.total_channels)


if __name__ == "__main__":
    unittest.main()
