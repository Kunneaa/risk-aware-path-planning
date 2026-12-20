import unittest

import numpy as np
from planner_utils import INF, build_physical_cost_map, plan_path_with_fallback

SCENE = dict(lane_offset_m=0, road_curvature_1pm=0.001, road_width_m=5,
             weather_condition="rain", road_surface_condition="wet",
             visibility_range_m=100, obstacle_distance_m=20,
             traffic_density_veh_per_km=15, relative_speed_mps=4, num_obstacles=8,
             ego_speed_mps=22, speed_limit_kmh=70, behavior_label="follow")


class Scenarios(unittest.TestCase):
    def test_grid(self):
        for behavior in ("follow", "stop", "yield", "lane_change", "overtake", "other"):
            row = dict(SCENE, behavior_label=behavior)
            path, cost, grid, meta, relaxed = plan_path_with_fallback(row, 0.5, 50, 61)
            self.assertEqual(grid.shape, (50, 61))
            self.assertTrue((grid[-6:] >= INF).all())
            self.assertEqual(path[0], meta["start"])
            self.assertEqual(path[-1], meta["goal"])
            self.assertTrue(np.isfinite(cost))
            self.assertEqual(meta["fsm_command"], "brake" if behavior == "stop" else "plan")
            self.assertFalse(relaxed)

    def test_sensor_validation(self):
        for p in (-0.1, 1.1, float("nan")):
            with self.assertRaises(ValueError):
                build_physical_cost_map(SCENE, p)
        for size in [(16, 21), (17, 20), (17.2, 22)]:
            with self.assertRaises(ValueError):
                build_physical_cost_map(SCENE, 0.5, *size)
        for row in (dict(SCENE, road_width_m=0), dict(SCENE, relative_speed_mps=float("inf"))):
            with self.assertRaises(ValueError):
                build_physical_cost_map(row, 0.25)
