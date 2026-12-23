"""AI 協助撰寫測試。"""
import unittest
from search import GRID, maze_dfs, river_bfs, safe, queens, shortest_grid, neighbors, endpoints

class Tests(unittest.TestCase):
    def test_paths(self):
        start, goal = endpoints(GRID)
        for path in [maze_dfs(GRID), shortest_grid(GRID)[0], shortest_grid(GRID,"lee")[0]]:
            self.assertEqual((path[0],path[-1]),(start,goal))
            self.assertTrue(all(b in neighbors(GRID,a) for a,b in zip(path,path[1:])))
        self.assertEqual(shortest_grid(GRID)[1], shortest_grid(GRID,"lee")[1])
    def test_river(self):
        p=river_bfs()
        self.assertEqual(len(p),8)
        self.assertTrue(all(safe(s) for s in p))
        self.assertEqual(p[0],(0,0,0,0))
        self.assertEqual(p[-1],(1,1,1,1))
        for a,b in zip(p,p[1:]):
            moved=[i for i in range(4) if a[i]!=b[i]]
            self.assertIn(0,moved)
            self.assertLessEqual(len(moved),2)
            if len(moved)==2:
                self.assertEqual(a[0],a[moved[1]])
    def test_queens(self):
        q=queens()
        self.assertEqual(len(set(q)),92)
        for p in q:
            self.assertEqual(len(set(p)),8)
            self.assertEqual(len({i-c for i,c in enumerate(p)}),8)
            self.assertEqual(len({i+c for i,c in enumerate(p)}),8)
    def test_weighted(self):
        w={(4,c):5 for c in range(1,8)}
        p,cost=shortest_grid(GRID,"dijkstra",w)
        self.assertEqual(cost,sum(w.get(q,1) for q in p[1:]))
        self.assertEqual(cost,shortest_grid(GRID,"astar",w)[1])

if __name__=="__main__":
    unittest.main()
