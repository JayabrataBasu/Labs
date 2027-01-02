"""Fast regression for scripts/levinthal_fig8.py (Levinthal 1997, Figure 8): peak counts of the firm engine's integer-fitness landscape.
Pinned counts are outputs of this implementation (seeds 1..5), not published values; the independent checks are the K = 0 single peak,
an independent re-enumeration of the weak-peak rule (the engine's `is_local_optimum` rule), and a generous band around Figure 8's reading (about 75 peaks at N = 10, K = 8)."""
import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "python"))


spec = importlib.util.spec_from_file_location("levinthal_fig8", ROOT / "scripts" / "levinthal_fig8.py")
fig8 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fig8)

PINNED = {  # (n, k) -> weak peak counts for seeds 1..5
    (8, 0): [1, 1, 1, 1, 1], (8, 2): [3, 9, 7, 7, 4], (8, 4): [10, 9, 15, 12, 15], (8, 7): [27, 26, 27, 33, 27],
    (10, 3): [10, 12, 24, 15, 24], (10, 8): [76, 76, 79, 76, 74]}


class Fig8(unittest.TestCase):
    def test_pinned_counts(self):
        for (n, k), expected in PINNED.items():
            self.assertEqual([fig8.count_peaks(n, k, s)[0] for s in range(1, 6)], expected, (n, k))

    def test_k0_has_exactly_one_peak_for_every_seed(self):
        for s in range(1, 30):
            self.assertEqual(fig8.count_peaks(10, 0, s), (1, 1))

    def test_count_agrees_with_an_independent_enumeration(self):
        for k in (2, 5):
            for seed in (1, 2):
                land = fig8.W.Landscape(8, k, "successive", seed)
                fit = [land.fitness(b) for b in range(256)]
                weak = sum(all(fit[b ^ (1 << d)] <= fit[b] for d in range(8)) for b in range(256))
                self.assertEqual(weak, fig8.count_peaks(8, k, seed)[0])

    def test_strict_never_exceeds_weak_and_peaks_grow_with_k(self):
        means = []
        for k in range(0, 9):
            weak, strict = fig8.study(10, k, range(1, 7), "successive")
            self.assertTrue(all(s <= w for s, w in zip(strict, weak)))
            means.append(sum(weak) / len(weak))
        self.assertTrue(all(a < b for a, b in zip(means, means[1:])), means)
        self.assertTrue(65 <= means[8] <= 85, means[8])   # Figure 8 reading: about 75 (approximate)


if __name__ == "__main__":
    unittest.main()
