# How driving risk changes a route

A notebook study of path planning in simulated traffic. The same road can lead to different routes depending on how nearby vehicles are expected to move. This project connects two behavior models to a grid of traversal costs, then uses A* to search that grid.

**Start with the [single-scenario walkthrough](05_planner_astar.ipynb)** to follow one planning decision. The [validation notebook](07_model_validation_report.ipynb) evaluates the prediction models separately.

| Question | Where to look |
| --- | --- |
| Which signals describe a driving situation? | [Feature definitions](FEATURE_EXPLANATION.md) and [preprocessing](00_data_standardization_feature_engineering.ipynb) |
| How are cut-ins and vehicle behavior predicted? | [Model training](01_ml_train.ipynb) and [risk calculation](02_risk_model.ipynb) |
| Which moves are ruled out or made more expensive? | [Hard constraints](03_rules.ipynb) and [cost map](04_costmap.ipynb) |
| How does the planner choose a route? | [A* example](05_planner_astar.ipynb), [batch visualization](06_demo_grid_visualization.ipynb) and [shared implementation](planner_utils.py) |

## Reproduce the study

Follow the [notebook guide](NOTEBOOK_GUIDE.md) in order from 00 through 07. The first notebook prepares a fixed split. Training creates the two model files used in later steps. The [planning guide](PATH_PLANNING_DETAILED_GUIDE.md) explains how the rules and costs interact.

Model validation here describes the simulated dataset. Real-world driving safety would require separate evaluation.

## Planner regression checks

Run `python -m unittest discover -s tests` with NumPy installed. The tests compare path costs against an independent Dijkstra implementation on 100 seeded grids. The shared planner uses octile distance, forbids diagonal moves through blocked corners and requests braking on a disconnected grid. Historical notebook figures may differ until regenerated. This is a simulation exercise with no vehicle safety validation.
