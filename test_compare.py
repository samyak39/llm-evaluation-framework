import unittest
from compare import compare

A = dict(task_id="a", resolved=True, turns=2)
B = dict(task_id="b", resolved=False, turns=4)


class Comparison(unittest.TestCase):
    def test_swaps(self):
        r = compare([A, B], [dict(B, resolved=True), dict(A, resolved=False)])
        self.assertEqual(r["baseline"], r["candidate"])
        self.assertEqual(r["regressed"], ["a"])
        self.assertEqual(r["fixed"], ["b"])

    def test_mismatch(self):
        with self.assertRaisesRegex(ValueError, "Unpaired"):
            compare([A], [B])

    def test_bad_inputs(self):
        for rows in ([], [A, A], [dict(A, turns=True)], [dict(A, resolved="False")]):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                compare(rows, [A])

    def test_stable(self):
        r = compare([A, B], [B, A])
        self.assertEqual(r["stable_fail"], ["b"])
        self.assertEqual(r["stable_pass"], ["a"])
        self.assertEqual(r["candidate"]["mean_turns"], 3)
