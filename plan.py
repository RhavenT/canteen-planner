"""唐若怀 | 四套餐单日排产整数规划实验，资源以 10 g 和半分钟为单位。"""
from pathlib import Path
import csv
import numpy as np
from scipy.optimize import linprog

A = np.array([[15, 12, 0, 0], [0, 2, 10, 2], [10, 8, 15, 20], [6, 5, 4, 3]])
CAP = np.array([4000, 1500, 5000, 960])
PROFIT = np.array([8, 7, 6.5, 4.5])


def solve(cap=CAP, profit=PROFIT, integer: bool = True, orders=None):
    mat, limits = A, np.asarray(cap)
    if orders is not None:
        if isinstance(orders, bool) or not isinstance(orders, (int, np.integer)) or int(orders) < 0:
            raise ValueError("orders must be a nonnegative integer")
        mat = np.vstack([A, np.ones(4, dtype=int)])
        limits = np.append(limits, int(orders))
    result = linprog(
        -np.asarray(profit),
        A_ub=mat,
        b_ub=limits,
        integrality=int(integer),
        method="highs",
        options={"mip_rel_gap": 0.0} if integer else {},
    )
    if not result.success:
        raise ValueError(result.message)
    x = np.rint(result.x).astype(int) if integer else result.x
    if not (np.all(mat @ x <= limits + 1e-6) and float(np.min(x)) >= -1e-9):
        raise RuntimeError("Solution violated resource constraints")
    return x, float(x @ np.asarray(profit))


def demand_scenarios():
    """Reoptimize both shifts under the same daily order limit."""
    overtime = CAP.copy()
    overtime[-1] += 48  # 24 minutes
    for orders in range(180, 301):
        x, before = solve(orders=orders)
        y, after = solve(cap=overtime, orders=orders)
        yield orders, *x, before, *y, after, after - before


def scenarios():
    yield "baseline", *solve()
    for i, name in enumerate(["meat", "eggs", "vegetables", "time"]):
        for pct in [-10, -5, 5, 10]:
            cap = CAP.copy()
            cap[i] = CAP[i] * (100 + pct) // 100
            yield f"{name}{pct:+}%", *solve(cap)
    for p in [8.5, 9, 9.5, 10]:
        yield f"pork_profit_{p}", *solve(profit=[p, 7, 6.5, 4.5])


if __name__ == "__main__":
    x, upper = solve(integer=False)
    print("LP", x, upper, "rounded slack", CAP - A @ np.rint(x))
    with Path(__file__).with_name("plans.csv").open("w", newline="", encoding="utf8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["case", "pork", "chicken", "tomato", "greens", "profit"])
        for name, qty, value in scenarios():
            writer.writerow([name, *qty, value])

    with Path(__file__).with_name("orders.csv").open("w", newline="", encoding="utf8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow([
            "orders", "pork", "chicken", "tomato", "greens", "profit",
            "pork2", "chicken2", "tomato2", "greens2", "profit2", "gain",
        ])
        writer.writerows(demand_scenarios())
