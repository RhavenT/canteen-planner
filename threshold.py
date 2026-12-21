"""唐若怀 | Classify each sales limit without assuming monotonicity."""
from decimal import Decimal, InvalidOperation
from pathlib import Path
import csv
import sys


def intervals(cost, rows):
    try:
        dec_cost = Decimal(str(cost))
    except InvalidOperation as exc:
        raise ValueError("nonnegative cost expected") from exc
    if not dec_cost.is_finite() or dec_cost < 0:
        raise ValueError("nonnegative cost expected")
    result = []
    for r in rows:
        n = int(r["orders"])
        delta = Decimal(str(r["gain"])) - dec_cost
        state = "盈利" if delta > 0 else "持平" if delta == 0 else "亏损"
        if result and result[-1][2] == state and result[-1][1] == n - 1:
            result[-1][1] = n
        else:
            result.append([n, n, state])
    return result


if __name__ == "__main__":
    with Path(__file__).with_name("orders.csv").open(encoding="utf8") as f:
        for a, b, s in intervals(sys.argv[1] if len(sys.argv) > 1 else "50", csv.DictReader(f)):
            print(f"{a}–{b} 份，加班相对基准方案{s}")
