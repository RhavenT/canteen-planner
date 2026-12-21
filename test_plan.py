from unittest import TestCase
from plan import *
class TestPlan(TestCase):
    def test_optimum(self):
        x,v=solve()
        self.assertEqual(v,1497.5)
        self.assertLessEqual(v,solve(integer=False)[1])
        self.assertTrue(np.all(x==np.floor(x)))
    def test_scenarios(self):
        result={name:p for name,x,p in scenarios()}
        self.assertEqual(len(result),21)
        self.assertEqual(result['time+5%']-result['baseline'],64.5)
        for r in ('time','eggs','meat','vegetables'):
            self.assertLessEqual(result[r+'-5%'],result['baseline'])
            self.assertGreaterEqual(result[r+'+5%'],result['baseline'])
    def test_invalid(self):
        with self.assertRaises(ValueError):
            solve(cap=[-1,0,0,0])
    def test_orders(self):
        cases=list(demand_scenarios())
        self.assertEqual([r[0] for r in cases],list(range(180,301)))
        for n,*r in cases:
            for i,minutes in [(0,480),(5,504)]:
                quantities=np.array(r[i:i+4])
                self.assertLessEqual(quantities.sum(),n)
                self.assertTrue(np.all(A @ quantities <= [4000,1500,5000,2*minutes]))
                self.assertEqual(quantities @ PROFIT, r[i+4])
            self.assertEqual(r[-1], r[9]-r[4])
            self.assertGreaterEqual(r[-1],0)
        self.assertEqual(cases[20][-1],36)
        self.assertEqual(cases[60][-1],60)
        self.assertEqual(cases[-1][-1],64.5)
    def test_orders_boundary(self):
        self.assertEqual(solve(orders=0)[1],0)
        for bad in [-1,1.5,True]:
            with self.assertRaises(ValueError):
                solve(orders=bad)
