import unittest

from homerf_sim.node import NodeKind, NodeState, make_data_node, make_voice_node


class TestNode(unittest.TestCase):
    def test_voice_node_starts_idle(self):
        v = make_voice_node("V1")
        self.assertEqual(v.state, NodeState.IDLE)
        self.assertTrue(v.is_voice())
        self.assertFalse(v.is_data())

    def test_data_node_carries_pending_frames(self):
        d = make_data_node("D1", pending_frames=3)
        self.assertEqual(d.pending_frames, 3)
        self.assertTrue(d.is_data())

    def test_transition_appends_to_history(self):
        v = make_voice_node("V1")
        v.transition(5, NodeState.SCANNING)
        v.transition(9, NodeState.SYNCHRONIZED)
        self.assertEqual(v.state, NodeState.SYNCHRONIZED)
        self.assertEqual(v.history, [(5, NodeState.SCANNING), (9, NodeState.SYNCHRONIZED)])


if __name__ == "__main__":
    unittest.main()
