"""Chụp rủi ro, bản đồ chi phí và đường A* của các cảnh cố định trên lưới nhỏ.

Đổi mã mà mốc lệch là kết quả lập đường đã đổi.
"""

import random
import sys
from itertools import pairwise
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from planner_utils import (
    INF,
    SURFACE_FACTOR,
    WEATHER_FACTOR,
    astar,
    check_rule_violation,
    compute_dynamic_risk,
    plan_path_with_fallback,
)

GRID = (40, 60)
SCENE = {
    "behavior_label": "follow",
    "weather_condition": "rain",
    "road_surface_condition": "wet",
    "visibility_range_m": 90,
    "lane_offset_m": 0.4,
    "road_curvature_1pm": 0.002,
    "road_width_m": 6,
    "obstacle_distance_m": 16,
    "num_obstacles": 8,
    "traffic_density_veh_per_km": 22,
    "relative_speed_mps": 5,
    "ego_speed_mps": 16,
    "speed_limit_kmh": 60,
}
RISKS = [
    ("clear", "dry"),
    ("night", "wet"),
    ("rain", "icy"),
    ("fog", "dry"),
    ("snow", "gravel"),  # hai nhãn không có trong bảng: hệ số mặc định
]
# Hai phía của từng ngưỡng: quá tốc độ 5 km/h; vật cản dưới 8 m, lại gần trên 2 m/s; lệch quá 45%.
RULES = [
    {"ego_speed_mps": 18.05},
    {"ego_speed_mps": 18.06},
    {"obstacle_distance_m": 7.9, "relative_speed_mps": 2.1},
    {"obstacle_distance_m": 8.1, "relative_speed_mps": 2.1},
    {"obstacle_distance_m": 7.9, "relative_speed_mps": 1.9},
    {"lane_offset_m": 2.69},
    {"lane_offset_m": -2.71},
]
CHANGES = {
    "theo xe trước": {},
    "nhường đường": {"behavior_label": "yield"},
    "dừng": {"behavior_label": "stop"},
    "đổi làn, đường rộng": {"behavior_label": "lane_change", "road_width_m": 9},
    "vượt, đường hẹp, vắng": {
        "behavior_label": "overtake",
        "road_width_m": 1.8,
        "num_obstacles": 3,
    },
    "nhãn lạ, xe trước đi nhanh hơn": {"behavior_label": "cruise", "relative_speed_mps": -3},
    "đường đông, áp sát nhanh": {
        "traffic_density_veh_per_km": 80,
        "relative_speed_mps": 20,
        "num_obstacles": 20,
    },
    "lệch trái, cua gắt sang phải": {"lane_offset_m": -1.6, "road_curvature_1pm": 0.02},
    "lệch phải, cua gắt sang trái": {"lane_offset_m": 1.6, "road_curvature_1pm": -0.02},
    "cua gắt sang trái, đổi làn": {"behavior_label": "lane_change", "road_curvature_1pm": -0.02},
    "cua gắt sang trái, vượt": {"behavior_label": "overtake", "road_curvature_1pm": -0.02},
    "quá tốc độ": {"ego_speed_mps": 21},
    "lệch hẳn sang phải": {"lane_offset_m": 5},
    "lệch hẳn sang trái": {"lane_offset_m": -5},
    "vật cản sát xe": {"lane_offset_m": 0, "obstacle_distance_m": 3},
    "vật cản ở mép lưới": {"obstacle_distance_m": 70},
}


def number(value):
    return f"{value:.8g}"


def outline(path):
    """Số ô của đường đi, rồi hai đầu và các ô đổi hướng dạng hàng,cột."""
    if path is None:
        return "không có"
    steps = [(b[0] - a[0], b[1] - a[1]) for a, b in pairwise(path)]
    ends = {0, len(path) - 1}
    corners = [cell for i, cell in enumerate(path) if i in ends or steps[i - 1] != steps[i]]
    return f"{len(path)} ô " + " ".join(f"{row},{column}" for row, column in corners)


def show(name, scene, p_cutin, *grid):
    path, score, cost, meta, _ = plan_path_with_fallback(scene, p_cutin, *grid)
    free = cost[cost < INF]
    print(
        f"{name}: {meta['fsm_command']}, rủi ro {number(meta['p_risk_dynamic'])}, "
        f"chặn {cost.size - free.size}/{cost.size} ô, tổng chi phí {number(free.sum())}, "
        f"mép đường {number(meta['road_upper'][-1])}–{number(meta['road_lower'][-1])}, "
        f"điểm {number(score)}, đường {outline(path)}"
    )


def random_scene(rng):
    return {
        "behavior_label": rng.choice(["follow", "yield", "lane_change", "overtake"]),
        "weather_condition": rng.choice(list(WEATHER_FACTOR)),
        "road_surface_condition": rng.choice(list(SURFACE_FACTOR)),
        "visibility_range_m": rng.uniform(30, 300),
        "lane_offset_m": rng.uniform(-1, 1),
        "road_curvature_1pm": rng.uniform(-0.01, 0.01),
        "road_width_m": rng.uniform(4, 9),
        "obstacle_distance_m": rng.uniform(5, 40),
        "num_obstacles": rng.randint(0, 14),
        "traffic_density_veh_per_km": rng.uniform(0, 60),
        "relative_speed_mps": rng.uniform(-5, 15),
        "ego_speed_mps": rng.uniform(5, 25),
        "speed_limit_kmh": rng.choice([50, 60, 80]),
    }


def random_grid(rng):
    cells = [INF if rng.random() < 0.3 else 170 * rng.random() for _ in range(80)]
    cells[0] = cells[-1] = 0
    return np.reshape(cells, (8, 10))


for weather, surface in RISKS:
    for visibility in (60, 250):
        base, low = compute_dynamic_risk(0.2, weather, surface, visibility)
        _, high = compute_dynamic_risk(0.8, weather, surface, visibility)
        print(
            f"rủi ro {weather}/{surface}, tầm nhìn {visibility} m: nền {number(base)}, "
            f"cắt làn 0.2 → {number(low)}, cắt làn 0.8 → {number(high)}"
        )
for change in RULES:
    print(f"luật cứng với {change}: vi phạm {check_rule_violation(SCENE | change)}")
for name, change in CHANGES.items():
    show(name, SCENE | change, 0.35, *GRID)
show("theo xe trước, lưới mặc định", SCENE, 0.35)

rng = random.Random(20261224)
for index in range(1, 7):
    show(f"cảnh ngẫu nhiên {index}", random_scene(rng), rng.random(), *GRID)
for index in range(1, 7):
    path, score = astar(random_grid(rng), (0, 0), (7, 9))
    print(f"lưới ngẫu nhiên {index}: điểm {number(score)}, đường {outline(path)}")
