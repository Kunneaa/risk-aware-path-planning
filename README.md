# Risk-Aware Path Planning

**Machine learning · Algorithms** · [DevVault checks](.devvault.toml) · [Original project guide](REFERENCE.md)

Connect predicted vehicle behavior to a cost map and path search in simulation.

## How it works

The [planner](planner_utils.py) validates sensor inputs and uses an eight-neighbor search without diagonal corner cutting. A disconnected route returns a braking request. The [tests](tests/) compare results on 100 seeded grids with a separate shortest-path implementation.

## Verify locally

Coverage applies to the planner module. Notebook training and real-world driving validation are outside these checks.

```sh
uv run --no-project -p3.12 --with pytest-cov --with numpy python -m pytest -q --cov=planner_utils --cov-fail-under=100
```

## Notebook guide

Read the [walkthrough](NOTEBOOK_GUIDE.md) before running notebooks in sequence. The [scenario example](05_planner_astar.ipynb) and [validation report](07_model_validation_report.ipynb) serve distinct purposes.
