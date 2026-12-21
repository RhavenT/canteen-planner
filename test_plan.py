"""Unit tests for the canteen integer programming model and break-even interval classifier."""
from pathlib import Path
from unittest import TestCase
import csv
import numpy as np

import plan
import threshold


class TestPlan(TestCase):
    def test_optimum(self):
        x, v = plan.solve()
        self.assertEqual(v, 1497.5)
        self.assertLessEqual(v, plan.solve(integer=False)[1])
        self.assertTrue(np.all(x == np.floor(x)))

    def test_scenarios(self):
        result = {name: p for name, x, p in plan.scenarios()}
        self.assertEqual(len(result), 21)
        self.assertEqual(result["time+5%"] - result["baseline"], 64.5)
        for r in ("time", "eggs", "meat", "vegetables"):
            self.assertLessEqual(result[r + "-5%"], result["baseline"])
            self.assertGreaterEqual(result[r + "+5%"], result["baseline"])

    def test_invalid(self):
        with self.assertRaises(ValueError):
            plan.solve(cap=[-1, 0, 0, 0])

    def test_orders(self):
        cases = list(plan.demand_scenarios())
        self.assertEqual([r[0] for r in cases], list(range(180, 301)))
        for n, *r in cases:
            for i, minutes in [(0, 480), (5, 504)]:
                quantities = np.array(r[i:i + 4])
                self.assertLessEqual(quantities.sum(), n)
                self.assertTrue(np.all(plan.A @ quantities <= [4000, 1500, 5000, 2 * minutes]))
                self.assertEqual(quantities @ plan.PROFIT, r[i + 4])
            self.assertEqual(r[-1], r[9] - r[4])
            self.assertGreaterEqual(r[-1], 0)
        self.assertEqual(cases[20][-1], 36)
        self.assertEqual(cases[36][5], 1461.0)
        self.assertEqual(cases[36][10], 1512.0)
        self.assertEqual(cases[60][-1], 60)
        self.assertEqual(cases[-1][-1], 64.5)

    def test_orders_boundary_and_numpy_int(self):
        self.assertEqual(plan.solve(orders=0)[1], 0)
        self.assertEqual(plan.solve(orders=np.int64(216))[1], 1461.0)
        for bad in [-1, 1.5, True]:
            with self.assertRaises(ValueError):
                plan.solve(orders=bad)

    def test_break_even(self):
        with Path(__file__).with_name("orders.csv").open(encoding="utf8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(threshold.intervals(50, rows), [[180, 215, "亏损"], [216, 300, "盈利"]])
        self.assertNotIn("盈利", [r[2] for r in threshold.intervals("64.5", rows)])
        self.assertEqual(threshold.intervals(36, rows)[0], [180, 210, "持平"])
        self.assertEqual(len(threshold.intervals(50, [{"orders": n, "gain": v} for n, v in enumerate([53, 49, 51])])), 3)
        with self.assertRaises(ValueError):
            threshold.intervals("abc", rows)
