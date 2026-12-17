import random
import unittest

from mirror_support import Separation, SupportBounds, SupportIndex


class SupportTest(unittest.TestCase):
    def test_empty(self):
        index = SupportIndex([])
        self.assertIsNone(index.bounds(-10))
        self.assertIsNone(index.separator(-1, 10))

    def test_larger_reflection_is_past_first_maximum(self):
        index = SupportIndex([1, 2, 4, 5, 5])
        self.assertEqual(index.bounds(5), SupportBounds(1, 4))
        self.assertEqual(index.separator(5, 6), Separation(5, False, True))
        self.assertEqual(index.separator(6, 5), Separation(5, True, False))

    def test_minimum_missing_from_larger(self):
        index = SupportIndex([1, 4, 7])
        self.assertEqual(index.separator(5, 11), Separation(1, True, False))
        self.assertIsNone(index.separator(11, 11))
        self.assertEqual(index.separator(4, 5), Separation(1, False, True))

    def test_big_signed_exact_values(self):
        b = 10**250
        index = SupportIndex([-b, -4, 8, b+1])
        self.assertEqual(index.bounds(1), SupportBounds(-b, b+1))
        self.assertEqual(index.bounds(-8), SupportBounds(-4, -4))
        self.assertFalse(index.contains(1, -4))
        self.assertEqual(index.separator(-8, 1), Separation(-4, True, False))
        self.assertIsNone(index.bounds(9*b))

    def test_invalid_inputs(self):
        with self.assertRaises(TypeError):
            SupportIndex([3, False])
        index = SupportIndex([2, 3])
        with self.assertRaises(TypeError):
            index.bounds(5.0)
        with self.assertRaises(TypeError):
            index.contains(5, None)
        with self.assertRaises(TypeError):
            index.separator(True, True)

    def test_differential(self):
        rng = random.Random(2243)
        for _ in range(400):
            points = {rng.randrange(-22, 23) for _ in range(rng.randrange(20))}
            index = SupportIndex(iter(points))
            targets = rng.sample(range(-45, 46), 12)
            naive = {t: {x for x in points if t-x in points} for t in targets}
            for first in targets:
                initial = naive[first]
                expected = SupportBounds(min(initial), max(initial)) if initial else None
                self.assertEqual(index.bounds(first), expected)
                for second in targets:
                    later = naive[second]
                    witness = index.separator(first, second)
                    if initial == later:
                        self.assertIsNone(witness)
                    else:
                        self.assertIsNotNone(witness)
                        self.assertEqual(witness.first_has_point, witness.point in initial)
                        self.assertEqual(witness.second_has_point, witness.point in later)
                        self.assertNotEqual(witness.first_has_point, witness.second_has_point)


if __name__ == "__main__":
    unittest.main()
