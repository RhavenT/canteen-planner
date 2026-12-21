"""唐若怀 | Classify each sales limit without assuming monotonicity."""
from pathlib import Path
import csv
from decimal import Decimal
def intervals(cost,rows):
    cost=Decimal(str(cost))
    if not cost.is_finite() or cost<0:raise ValueError('nonnegative cost expected')
    result=[]
    for r in rows:
        n=int(r['orders']);delta=Decimal(r['gain'])-cost
        state='盈利' if delta>0 else '持平' if delta==0 else '亏损'
        if result and result[-1][2]==state and result[-1][1]==n-1:result[-1][1]=n
        else:result.append([n,n,state])
    return result
if __name__=='__main__':
    import sys
    with Path(__file__).with_name('orders.csv').open() as f:
        for a,b,s in intervals(sys.argv[1] if len(sys.argv)>1 else '50',csv.DictReader(f)):
            print(f'{a}–{b} 份，加班相对基准方案{s}')
