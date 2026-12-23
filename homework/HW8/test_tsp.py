"""驗證五個演算法、最短路徑基準與梯度公式。"""
import unittest
from random import Random

from tsp import (CITIES, distance_matrix, length, valid, improvement,
                 hill_climbing, simulated_annealing, gradient_descent,
                 greedy, exact, relaxation_objective, relaxation_gradient)


class TSPTests(unittest.TestCase):
    def test_all_routes(self):
        d = distance_matrix(CITIES)
        initial = [0] + Random(2026).sample(range(1, len(d)), len(d) - 1)
        optimal = length(exact(d), d)
        answers = [improvement(initial, d), hill_climbing(initial, d),
                   simulated_annealing(initial, d), gradient_descent(d),
                   greedy(d)]
        for answer in answers:
            route = answer[0]
            self.assertTrue(valid(route, len(d)))
            self.assertEqual(route[0], 0)
            self.assertGreaterEqual(length(route, d), optimal - 1e-9)
        for answer in answers[:3]:
            self.assertLessEqual(length(answer[0], d), length(initial, d))
        for before, after, _ in answers[3][2]:
            self.assertLessEqual(after, before)

    def test_gradient_finite_difference(self):
        d = distance_matrix(CITIES[:4])
        rng = Random(12)
        p = [[rng.uniform(0.2, 0.8) for _ in range(4)] for _ in range(4)]
        g = relaxation_gradient(p, d)
        eps = 1e-6
        for k in range(4):
            for i in range(4):
                p[k][i] += eps
                high = relaxation_objective(p, d)
                p[k][i] -= 2 * eps
                low = relaxation_objective(p, d)
                p[k][i] += eps
                self.assertAlmostEqual(g[k][i], (high - low) / (2 * eps), places=6)

    def test_square(self):
        d = distance_matrix([(0, 0), (1, 0), (1, 1), (0, 1)])
        self.assertAlmostEqual(length(exact(d), d), 4.0)
        self.assertAlmostEqual(length(greedy(d)[0], d), 4.0)
        self.assertAlmostEqual(length(improvement([0, 2, 1, 3], d)[0], d), 4.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
