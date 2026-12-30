import unittest

from simulate_protocol import (
    balanced_ternary_observation,
    chain_hash,
    simulate_compensation,
    simulate_error_handling,
    simulate_sensor,
)


class SimulationTests(unittest.TestCase):
    def test_balanced_ternary_observation(self):
        self.assertEqual(balanced_ternary_observation(-0.5), -1)
        self.assertEqual(balanced_ternary_observation(0.0), 0)
        self.assertEqual(balanced_ternary_observation(0.5), 1)

    def test_sensor_simulation_is_deterministic(self):
        first = simulate_sensor(seed=7, steps=10)
        second = simulate_sensor(seed=7, steps=10)
        self.assertEqual(first, second)
        self.assertTrue(all(-1 <= item["trit"] <= 1 for item in first))

    def test_append_only_error_chain_is_reproducible(self):
        first = simulate_error_handling(seed=4)
        second = simulate_error_handling(seed=4)
        self.assertEqual(first, second)
        self.assertTrue(first["chain_root"])

    def test_chain_hash_changes_with_event(self):
        first = chain_hash("0" * 64, {"round": 1, "channel": 1})
        second = chain_hash("0" * 64, {"round": 1, "channel": 2})
        self.assertNotEqual(first, second)

    def test_compensation_simulation(self):
        report = simulate_compensation(seed=5)
        self.assertEqual(report["opening_amount"], 100.0)
        self.assertTrue(report["repeat_loss_rule"])


if __name__ == "__main__":
    unittest.main()
