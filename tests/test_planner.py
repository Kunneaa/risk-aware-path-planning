"""Independent shortest-path comparison on small, reproducible simulation grids."""
import math
import unittest
from unittest.mock import patch

import numpy as np

from planner_utils import INF, astar, plan_path_with_fallback


def oracle(grid):
    remaining = {cell for cell, val in np.ndenumerate(grid) if val < INF}
    distance = {cell: math.inf for cell in remaining}
    distance[0, 0] = 0
    while remaining:
        u = min(remaining, key=distance.get)
        remaining.remove(u)
        for v in remaining:
            dy, dx = abs(u[0]-v[0]), abs(u[1]-v[1])
            if max(dy, dx) != 1:
                continue
            if max(grid[u[0], v[1]], grid[v[0], u[1]]) >= INF:
                continue
            weight = math.sqrt(dx+dy) + grid[v]/100
            distance[v] = min(distance[v], distance[u]+weight)
    return distance[grid.shape[0]-1, grid.shape[1]-1]


class PlannerTest(unittest.TestCase):
    def test_optimal(self):
        rng = np.random.default_rng(20261220)
        for _ in range(100):
            grid = rng.integers(0, 170, size=(6, 7)).astype(float)
            grid[rng.random(grid.shape) < 0.22] = INF
            grid[0, 0] = grid[-1, -1] = 0
            path, cost = astar(grid, (0, 0), (5, 6))
            self.assertAlmostEqual(cost, oracle(grid))
            if path:
                self.assertEqual((path[0], path[-1]), ((0, 0), (5, 6)))
                self.assertTrue(all(grid[cell] < INF for cell in path))

    def test_corner(self):
        self.assertEqual(astar([[0, INF], [INF, 0]], (0, 0), (1, 1)), (None, math.inf))
        self.assertEqual(astar([[0, INF], [0, 0]], (0, 0), (1, 1))[1], 2)

    def test_endpoint(self):
        self.assertEqual(astar([[5]], (0, 0), (0, 0)), ([(0, 0)], 0))
        self.assertEqual(astar([[np.inf]], (0, 0), (0, 0)), (None, math.inf))

    def test_invalid(self):
        for grid in [[], [0], [[-1]], [[np.nan]]]:
            with self.assertRaises(ValueError):
                astar(grid, (0, 0), (0, 0))
        for start in [(-1, 0), (1, 0), (0.5, 0), (True, 0), None]:
            with self.assertRaises(ValueError):
                astar([[0]], start, (0, 0))

    def test_no_path(self):
        scene = np.array([[0, INF, 0]]), {'start': (0, 0), 'goal': (0, 2)}
        with patch('planner_utils.build_physical_cost_map', return_value=scene):
            path, _, _, meta, _ = plan_path_with_fallback({}, 0.4)
        self.assertIsNone(path)
        self.assertEqual(meta['fsm_command'], 'brake')
