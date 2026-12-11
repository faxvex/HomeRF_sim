import unittest

from homerf_sim.node import NodeState
from homerf_sim.simulation import build_demo_network, run_demo


class TestDemoScenario(unittest.TestCase):
    def test_build_demo_network_registers_five_nodes(self):
        cp = build_demo_network()
        cp.log.quiet = True
        self.assertEqual(len(cp.nodes), 5)

    def test_run_demo_consumes_all_pending_data_frames_eventually(self):
        cp = run_demo(superframes=30)
        cp.log.quiet = True
        remaining = sum(n.pending_frames for n in cp.nodes.values() if n.is_data())
        self.assertEqual(remaining, 0)

    def test_run_demo_voice_nodes_transmit_every_superframe(self):
        cp = run_demo(superframes=5)
        for node in cp.nodes.values():
            if node.is_voice():
                count = sum(1 for _, s in node.history if s == NodeState.ISOCHRONOUS)
                self.assertEqual(count, 5)

    def test_demo_is_reproducible_with_same_seed(self):
        cp1 = run_demo(superframes=10, seed=7)
        cp2 = run_demo(superframes=10, seed=7)
        self.assertEqual(cp1.log.dump(), cp2.log.dump())


if __name__ == "__main__":
    unittest.main()
