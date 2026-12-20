"""唐若怀 | 四套餐单日排产实验，资源以 10 g 和半分钟为单位。"""
import numpy as np
from scipy.optimize import linprog
import csv
from pathlib import Path

A = np.array([[15,12,0,0],[0,2,10,2],[10,8,15,20],[6,5,4,3]])
CAP = np.array([4000,1500,5000,960])
PROFIT = np.array([8,7,6.5,4.5])

def solve(cap=CAP, profit=PROFIT, integer=True):
    result = linprog(-np.asarray(profit), A_ub=A,b_ub=cap,
                     integrality=int(integer), method='highs',
                     options={'mip_rel_gap':0.0} if integer else {})
    if not result.success:
        raise ValueError(result.message)
    x = np.rint(result.x).astype(int) if integer else result.x
    assert np.all(A@x<=cap+1e-6) and min(x)>=0
    return x, x@profit

def scenarios():
    yield 'baseline',*solve()
    for i,name in enumerate(['meat','eggs','vegetables','time']):
        for pct in [-10,-5,5,10]:
            cap = CAP.copy()
            cap[i] = CAP[i]*(100+pct)//100
            yield f'{name}{pct:+}%',*solve(cap)
    for p in [8.5,9,9.5,10]:
        yield f'pork_profit_{p}',*solve(profit=[p,7,6.5,4.5])

if __name__=='__main__':
    x, upper = solve(integer=False)
    print('LP',x,upper,'rounded slack',CAP-A@np.rint(x))
    with Path(__file__).with_name('plans.csv').open('w',newline='') as file:
        writer=csv.writer(file)
        writer.writerow(['case','pork','chicken','tomato','greens','profit'])
        for name,qty,value in scenarios():
            writer.writerow([name,*qty,value])
