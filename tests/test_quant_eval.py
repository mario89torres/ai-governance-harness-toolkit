import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO_ROOT, "quant_eval"))

from shannon_devig_eval import devig_pair, evaluate_dataset
from concurrency_ruin_sim import simulate_concurrent_exposure
from cusum_drift_radar import run_cusum_by_segment

SYNTHETIC_CSV = os.path.join(REPO_ROOT, "quant_eval", "data", "synthetic_lab_dataset.csv")


class TestQuantEvalSuite(unittest.TestCase):
    def test_devig_pair_removes_margin(self):
        # Symmetric 1.90 / 1.90 market has 5.26% overround -> clean probability must be 0.50
        p = devig_pair(1.90, 1.90)
        self.assertAlmostEqual(p, 0.50, places=4)

    def test_shannon_eval_runs_deterministically(self):
        res = evaluate_dataset(SYNTHETIC_CSV, n_boot=200, seed=42, verbose=False)
        self.assertEqual(res["n_rows"], 1000)
        self.assertGreater(res["n_events"], 100)
        self.assertLessEqual(res["ci95_lo"], res["delta_log_loss"])
        self.assertGreaterEqual(res["ci95_hi"], res["delta_log_loss"])

    def test_concurrency_ruin_monotonic_with_unit_size(self):
        rows = simulate_concurrent_exposure(n_universes=200, seed=42, verbose=False)
        ruin_small = rows[0]["ruin_prob_pct"]   # 0.5% unit
        ruin_large = rows[-1]["ruin_prob_pct"]  # 5.0% unit
        self.assertLess(ruin_small, ruin_large)

    def test_cusum_detects_drifting_segment(self):
        rep = run_cusum_by_segment(SYNTHETIC_CSV, verbose=False)
        self.assertGreaterEqual(len(rep), 3)
        self.assertIn("total_over", rep)
        self.assertEqual(rep["total_over"]["status"], "ALARM_DRIFT_ACTIVE")
        self.assertEqual(rep["total_under"]["status"], "STABLE_NOMINAL")


if __name__ == "__main__":
    unittest.main()
