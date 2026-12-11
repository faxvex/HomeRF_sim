import unittest

from homerf_sim.superframe import SuperFrame, MAX_VOICE_SLOTS


class TestSuperFrame(unittest.TestCase):
    def test_total_length_is_sum_of_phases(self):
        sf = SuperFrame(beacon_ticks=1, voice_slots=4, ticks_per_voice_slot=2, csma_minislots=8, ticks_per_minislot=1)
        self.assertEqual(sf.total_length, 1 + 4 * 2 + 8 * 1)

    def test_phase_boundaries(self):
        sf = SuperFrame(beacon_ticks=1, voice_slots=2, ticks_per_voice_slot=1, csma_minislots=3, ticks_per_minislot=1)
        self.assertEqual(sf.phase_at(0), "beacon")
        self.assertEqual(sf.phase_at(1), "tdma")
        self.assertEqual(sf.phase_at(2), "tdma")
        self.assertEqual(sf.phase_at(3), "csma")
        self.assertEqual(sf.phase_at(5), "csma")

    def test_phase_at_rejects_out_of_range_offset(self):
        sf = SuperFrame()
        with self.assertRaises(ValueError):
            sf.phase_at(-1)
        with self.assertRaises(ValueError):
            sf.phase_at(sf.total_length)

    def test_voice_slot_index(self):
        sf = SuperFrame(beacon_ticks=1, voice_slots=3, ticks_per_voice_slot=2, csma_minislots=1)
        self.assertEqual(sf.voice_slot_index(1), 0)
        self.assertEqual(sf.voice_slot_index(2), 0)
        self.assertEqual(sf.voice_slot_index(3), 1)
        self.assertEqual(sf.voice_slot_index(5), 2)

    def test_voice_slot_index_rejects_non_tdma_offset(self):
        sf = SuperFrame()
        with self.assertRaises(ValueError):
            sf.voice_slot_index(0)  # beacon

    def test_rejects_too_many_voice_slots(self):
        with self.assertRaises(ValueError):
            SuperFrame(voice_slots=MAX_VOICE_SLOTS + 1)

    def test_rejects_zero_voice_slots(self):
        with self.assertRaises(ValueError):
            SuperFrame(voice_slots=0)


if __name__ == "__main__":
    unittest.main()
