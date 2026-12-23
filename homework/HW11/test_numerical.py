"""AI 協助撰寫的自動測試。"""
import unittest
from numerical import *

class Tests(unittest.TestCase):
    def test_derivative(self):
        self.assertAlmostEqual(derivative(lambda x:x*x,3),6,places=7)
        for a,b in zip(gradient(f,[1,2,3]),[2,4,6]):
            self.assertAlmostEqual(a,b,places=7)
    def test_integral(self):
        self.assertAlmostEqual(integral_1d(lambda x:x*x,0,1),1/3,places=6)
        self.assertAlmostEqual(integral(f,[0,0],[1,1],100),2/3,places=4)
        self.assertEqual(integral(f,[0]*100,[1]*100,1),25)
        self.assertAlmostEqual(separable_integral([lambda t:t*t]*100,[0]*100,[1]*100),100/3,places=4)
    def test_mc(self):
        for n in [1,2,5,100]:
            value,se=monte_carlo(f,[0]*n,[1]*n)
            self.assertLess(abs(value-n/3),5*se)
        self.assertAlmostEqual(mc_1d(lambda x:x*x,0,1)[0],monte_carlo(f,[0],[1])[0])
    def test_grid_limit(self):
        with self.assertRaises(ValueError):
            integral(f,[0]*100,[1]*100,2)
    def test_constant(self):
        self.assertAlmostEqual(integral(lambda x:2,[0,0],[2,3],10),12)

if __name__=="__main__":
    unittest.main()
