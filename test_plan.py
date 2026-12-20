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
