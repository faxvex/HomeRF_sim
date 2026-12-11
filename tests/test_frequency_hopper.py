import unittest

from homerf_sim.frequency_hopper import FrequencyHopper, TOTAL_CHANNELS


class TestFrequencyHopper(unittest.TestCase):
    def test_sequence_is_a_permutation(self):
        hopper = FrequencyHopper(network_id=12345)
        seen = {hopper.channel_at(i) for i in range(TOTAL_CHANNELS)}
        self.assertEqual(seen, set(range(TOTAL_CHANNELS)))

    def test_same_network_id_same_sequence(self):
        a = FrequencyHopper(network_id=777)
        b = FrequencyHopper(network_id=777)
        for i in range(10):
            self.assertEqual(a.channel_at(i), b.channel_at(i))

    def test_different_network_id_usually_different_sequence(self):
        a = FrequencyHopper(network_id=1)
        b = FrequencyHopper(network_id=2)
        self.assertNotEqual(
            [a.channel_at(i) for i in range(10)],
            [b.channel_at(i) for i in range(10)],
        )

    def test_sequence_wraps_around(self):
        hopper = FrequencyHopper(network_id=5)
        self.assertEqual(hopper.channel_at(0), hopper.channel_at(TOTAL_CHANNELS))

    def test_rejects_too_small_channel_count(self):
        with self.assertRaises(ValueError):
            FrequencyHopper(network_id=1, total_channels=1)

    def test_channel_for_tick_advances_per_superframe(self):
        hopper = FrequencyHopper(network_id=99)
        sf_len = 13
        ch0 = hopper.channel_for_tick(0, sf_len)
        ch1 = hopper.channel_for_tick(sf_len, sf_len)
        self.assertEqual(ch0, hopper.channel_at(0))
        self.assertEqual(ch1, hopper.channel_at(1))


if __name__ == "__main__":
    unittest.main()
