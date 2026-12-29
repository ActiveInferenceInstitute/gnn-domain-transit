# Developer guide

[Project entry](../README.md) · [Methods](methods.md) · [Transit API](api/index.md) · [Contribute](HANDOFF.md) · [Working agreement](../AGENTS.md) · [Program standards](https://github.com/ActiveInferenceInstitute/gnn-research/blob/main/STANDARDS.md)

Run the offline checks from the root with `PYTHON=python3.15 sh run.sh check` and `PYTHON=python3.14 sh run.sh check`. Git and a POSIX shell are required. The reference path works from this checkout alone. See [the paper](../paper/gnn-domain-transit.pdf) and [the build guide](manuscript/README.md) for the separate rendering prerequisites. The [study descriptions](../studies/synthesis.md) explain the paired comparisons. Use `--sample` to select the dataset independently of the backend. The original control and its fixtures are documented below.

- [events.py](../src/gnn_transit/events.py) validates the versioned fixture and generates seeded worlds, including the timing of public messages.
- [dispatch.py](../src/gnn_transit/dispatch.py) validates the public view and implements the three hold rules.
- [transfers.py](../src/gnn_transit/transfers.py) orders events, boards FIFO subject to capacity and computes the passenger ledger.
- [experiment.py](../experiment.py) checks the model binding, validates feeder chronology in `experiment.run` and writes digest-linked public and evaluator traces.
- [independent_scorer.py](../tests/independent_scorer.py) reconstructs readiness, assignments and costs from the traces, with no imports from the simulator.
- [paper_data.py](../scripts/paper_data.py) reruns the matched development pilot and rewrites `evidence/pilot.json` after independent scoring.

The v1 parser pin in [GNN.md](../.github/GNN.md) applies to the original passive-filter fixture. The domain experiment checks its [model binding](../models/transfer-holds.binding.json) offline and exercises the declared equations through its tests. It has no external-parser dependency.

## Reproduction and publication

[Study methods](methods.md) · [Paper and build instructions](manuscript/README.md) · [Release checklist](release.md) · [Pilot data](../evidence/pilot.json) · [Change log](../CHANGELOG.md)
