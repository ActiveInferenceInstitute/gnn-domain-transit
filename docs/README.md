# Developer guide

[Project entry](../README.md) · [Methods](methods.md) · [Codex handoff](HANDOFF.md) · [Working agreement](../AGENTS.md) · [Program standards](https://github.com/ActiveInferenceInstitute/gnn-research/blob/main/STANDARDS.md)

Run the offline gate with `PYTHON=python3.12 sh run.sh` and `PYTHON=python3.13 sh run.sh`. For a locked environment use `uv run --frozen --offline python -m unittest discover -s tests`. The gate discovers both the passive-filter and interchange suites and checks the original reference after discovery. No credentials, network or sibling clone are required.

- [events.py](../src/gnn_transit/events.py) validates the versioned fixture and generates seeded worlds, including the timing of public messages.
- [dispatch.py](../src/gnn_transit/dispatch.py) validates the public view and implements the three hold rules.
- [transfers.py](../src/gnn_transit/transfers.py) orders events, boards FIFO subject to capacity and computes the passenger ledger.
- [experiment.py](../experiment.py) checks the model binding and writes digest-linked public and evaluator traces.
- [independent_scorer.py](../tests/independent_scorer.py) reconstructs readiness, assignments and costs from the traces, with no imports from the simulator.
- [paper_data.py](../scripts/paper_data.py) reruns the matched development pilot and rewrites `evidence/pilot.json` after independent scoring.

The v1 parser pin in [GNN.md](../.github/GNN.md) applies to the original passive-filter fixture. The domain experiment checks its [model binding](../models/transfer-holds.binding.json) offline and exercises the declared equations through its tests. It has no external-parser dependency.

## Reproduction and publication

[Study methods](methods.md) · [Paper and build instructions](manuscript/README.md) · [Release checklist](release.md) · [Pilot data](../evidence/pilot.json) · [Change log](../CHANGELOG.md)
