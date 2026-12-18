import os
import random
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from backoff_calc import compute_schedule, format_seconds


class ComputeScheduleTest(unittest.TestCase):
    def test_plain_doubling_with_cap(self):
        rows = compute_schedule(base=1, factor=2, cap=60, attempts=8)
        self.assertEqual(
            [r["delay"] for r in rows], [1, 2, 4, 8, 16, 32, 60, 60]
        )
        self.assertEqual(rows[-1]["cumulative"], 183)

    def test_full_jitter_within_raw(self):
        rows = compute_schedule(
            1, 2, 60, 20, jitter="full", rng=random.Random(42)
        )
        for row in rows:
            self.assertGreaterEqual(row["delay"], 0)
            self.assertLessEqual(row["delay"], row["raw"])

    def test_equal_jitter_at_least_half_raw(self):
        rows = compute_schedule(
            1, 2, 60, 20, jitter="equal", rng=random.Random(42)
        )
        for row in rows:
            self.assertGreaterEqual(row["delay"], row["raw"] / 2)
            self.assertLessEqual(row["delay"], row["raw"])

    def test_seed_reproducible(self):
        a = compute_schedule(1, 2, 60, 5, "full", random.Random(7))
        b = compute_schedule(1, 2, 60, 5, "full", random.Random(7))
        self.assertEqual(a, b)

    def test_invalid_inputs(self):
        for kwargs in (
            dict(base=0, factor=2, cap=60, attempts=3),
            dict(base=1, factor=0.5, cap=60, attempts=3),
            dict(base=1, factor=2, cap=0, attempts=3),
            dict(base=1, factor=2, cap=60, attempts=0),
            dict(base=1, factor=2, cap=60, attempts=3, jitter="wild"),
        ):
            with self.assertRaises(ValueError):
                compute_schedule(**kwargs)


class FormatSecondsTest(unittest.TestCase):
    def test_formats(self):
        self.assertEqual(format_seconds(0.5), "0.5s")
        self.assertEqual(format_seconds(12), "12s")
        self.assertEqual(format_seconds(90), "1m30s")
        self.assertEqual(format_seconds(183), "3m3s")
        self.assertEqual(format_seconds(7500), "2h5m")


if __name__ == "__main__":
    unittest.main()
