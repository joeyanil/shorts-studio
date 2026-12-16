# lab/ - interpretability experiments (Phase 1: toy superposition)

Run a job through the bridge (jobs/NNN_name.py calls `run.main([...])`). Results come back in `results/<job>/`.

- `labcore/` core (logging, pre-registration, caching), toy model, metrics
- `experiments/h1.py` H1: sparse features get packed into fewer dimensions
- `prereg/` plans written BEFORE running; `run.py h1` refuses to run without one
- `tests/` `python3 -m pytest -q lab/tests`

Rule: the git history must show the prereg commit before the results commit.
