# Transfer protection and headway regulation in stochastic transit networks

[Read the paper](paper/gnn-domain-transit.pdf) · [Manuscript source](docs/manuscript/) · [Reproduce the work](docs/release.md) · [Evidence](evidence/) · [Contribute](docs/HANDOFF.md) · [Source on main](https://github.com/ActiveInferenceInstitute/gnn-domain-transit/tree/main)

Daniel Ari Friedman · Active Inference Institute · [daniel@activeinference.institute](mailto:daniel@activeinference.institute)

**Preprint** · [DOI 10.5281/zenodo.25581855](https://doi.org/10.5281/zenodo.25581855) · [Concept DOI 10.5281/zenodo.25247928](https://doi.org/10.5281/zenodo.25247928) · [Source release v2026.12.23](https://github.com/ActiveInferenceInstitute/gnn-domain-transit/tree/v2026.12.23) · [Zenodo record 25581855](https://zenodo.org/records/25581855) · [alphaXiv AI Track discussion](https://www.alphaxiv.org/abs/2612.stochastic-transit-transfer-headway-regulation) · [Exploratory analysis](exploratory/) · [Offline HTML](paper/gnn-domain-transit.html)

For software citations, use the [GNN release index](https://github.com/ActiveInferenceInstitute/.github/blob/main/standards/gnn-releases.md) and the [core archive](https://doi.org/10.5281/zenodo.25306355). For an exact replay, follow the original engine revisions recorded with each result. The calendar date groups releases and does not override those pins.

## Transfer holding with successor uncertainty

When does a noisy successor forecast improve holds across a recurring capacity-constrained queue?

Update the two-point successor law from a noisy dispatch message and retain capacity overflow. The score measures accrued passenger-seconds per interchange episode. Lower raw scores are better.

[Design](studies/primary/discussion.md) · [GNN model](studies/primary/model.gnn.md) · [Frozen operators](studies/primary/operators.py) · [Settings](settings/primary.json) · [Earlier results](evidence/primary.json) · [Validation results](evidence/validation-primary.json)

## Headway holding against demand-induced bunching

Does headway regulation offset the arrival-load dwell feedback after a running-time shock?

Holding uses the previous departure and thereby responds to unequal headways during a disturbance. The score measures platform and holding passenger-seconds per corridor. Lower raw scores are better.

[Design](studies/second/discussion.md) · [GNN model](studies/second/model.gnn.md) · [Frozen operators](studies/second/operators.py) · [Settings](settings/second.json) · [Earlier results](evidence/second.json) · [Validation results](evidence/validation-second.json)

Both studies use paired synthetic worlds. Keep their units separate. The evaluator can use hidden states when scoring choices. A tied score can arise even when the actions differ.

[Research context](studies/synthesis.md) · [Formal assumptions](formal/README.md) · [Shared methods](https://github.com/ActiveInferenceInstitute/gnn-research) · [Independent checks](https://github.com/ActiveInferenceInstitute/gnn-benchmarks)

## Paired decision-time comparisons (2026-12-29)

Run the [decision-time runner](studies/decision_time.py) from the repository root with distinct development seeds from 10000 through 10063. Each seed generates one synthetic world shared by the baseline and proposal. Use `primary` or `second`.

```sh
python3.15 -m studies.decision_time primary 10001 10002
```

The [transfer policy](studies/primary/online.py) receives the current message, readiness, rider counts and residual queue. The simulator settles the realized successor gap after the hold. The [corridor policy](studies/second/online.py) receives the bus and stop indices, arrival, preceding departure and end of dwell. Calls follow decision time across stops, with ties ordered by stop and bus. The simulator keeps the travel matrix private.

The JSON report (`gnn-decision-time-pairs/2026-12-29`) includes both arms’ decisions, scores and recovery values for each seed. Positive `gain` favors the proposal. Each entry in `steps` records the released observation, its SHA-256 `inputs` digest and the action. See the [examples guide](examples/README.md) for a custom policy and the [trace](examples/trace.py) of historical stress seed 60000.

The comparison and trace are unregistered diagnostics. They leave all registrations, draws and evidence unchanged. The frozen operators and JAX kernels use batch inputs that can expose unreleased values. Archived episode digests cannot establish what was available at each decision.

## Run the offline checks

Use Python 3.14 or 3.15, Git and a POSIX shell. Run the commands from the repository root. Only execute trusted local study components.

On macOS, CI runs the full reference suite and replays both frozen registered studies with Python 3.14 and 3.15. Some checks compare regenerated floating-point evidence byte for byte, which can depend on the platform math library. Ubuntu runs the policy and observation tests on Python 3.15.

```sh
export PYTHON=python3.15
sh run.sh quick
sh run.sh check
PYTHON=python3.14 sh run.sh check
```

## Compare the same sample across engines

Choose `primary` or `second` and specify the sample explicitly. The `historical` ledgers contain the original study runs. The `validation` ledgers use an independent generator and evaluator. The `registered` sample belongs to the subsequent public protocol. Run its full verification after the corresponding draw and evidence have been committed.

```sh
PYTHON=python3.15 sh run.sh round verify --all
sh run.sh inference primary --sample registered --backend reference
sh run.sh inference second --sample validation --backend reference
sh run.sh inference primary --sample historical --backend reference
```

For the optional native checks, keep the same study and sample. Use a configured CPU JAX environment with 64-bit precision. RxInfer requires Julia and its pinned project dependencies. Install them before an offline run.

```sh
PYTHON=/path/to/jax/bin/python sh run.sh inference primary --sample registered --backend jax
PYTHON=python3.15 sh run.sh inference primary --sample registered --backend rxinfer
```

Compare only estimates that share the same labels, observation rules and prior. The two settings within a sample reuse worlds. Compute the change within each matched world before estimating its uncertainty. These simulations require separate empirical validation.

## Replay the earlier studies

```sh
sh run.sh study plan second
sh run.sh study verify primary
sh run.sh validate --all --quick
sh run.sh full
```

The earlier paired studies each use 64 development worlds and 128 worlds in each of two evaluation settings. The [validation summary](evidence/validation-summary.json) covers 512 fresh labels per study under each setting. Preserve the old ledgers when comparing new implementations.

## Earlier controls and reproduction notes

[Study protocol](docs/generative.md) · [Shared methodology](vendor/gnn_research/METHODS.md) · [Claims](docs/claims.md) · [Build the paper](docs/manuscript/README.md) · [License](LICENSE)

The original controls retain their historical model names and file identifiers. The new study protocols use separate records. The [developer guide](docs/README.md) covers the original fixtures.

**When should a bus wait for a connection?**

An offline synthetic interchange compares timetable, headway and transfer-aware dispatch with common passenger and travel draws. Two routes, each carrying three buses with 20 seats, exchange passengers at one stop. Decisions use current counts and a delayed message when available. The evaluator accounts for through riders, arrivals to the platform and journeys still unresolved at closing.

### Run the interchange

Use Python 3.14 or later. No third-party dependencies are needed.

```sh
sh run.sh
python3 experiment.py --config fixtures/small.json --seed 17 --output output/run-17.json
python3 tests/independent_scorer.py fixtures/small.json output/run-17.json output/run-17.evaluator.json
python3 scripts/paper_data.py
```

The experiment defaults to transfer-aware dispatch. Add `--policy timetable` or `--policy headway` and use a distinct output name to compare policies on the same world. The public JSON records events, decisions and aggregate costs available from public counts. The evaluator JSON adds hidden rider and vehicle records, detailed scores and the digest of the paired public output. The pilot script regenerates [the audited development results](evidence/pilot.json) across ten matched worlds. The [methods note](docs/methods.md) defines delay, missed connections, closing and the observation boundary.

### Reproduce the passive-filter control

```sh
python3 reference.py
```

The separate v1 control verifies the GNN digest against the stored parser record and emits one `gnn-research/reference-v1` JSON object. The [expected output](tests/expected.json) comes from enumerating the four latent paths for a two-step passive filter over connection risk. The domain experiment has its own [GNN specification](models/transfer-holds.gnn.md) and [binding](models/transfer-holds.binding.json).

### Research scope

The synthetic pilot measures delay and missed planned connections on one fixture. It assumes fixed walk times and no influence of holds on downstream buses or usage. The [implementation brief](docs/HANDOFF.md) outlines future comparisons and replay work.

[Developer guide](docs/README.md) · [Agent instructions](AGENTS.md) · [Citation](CITATION.cff) · [License](LICENSE)

### Follow-up analysis

How sensitive is the transfer-aware versus headway ranking to the unfinished-journey penalty?

The mean ranking reverses at 823.1 seconds per unresolved rider. Omitting one world moves that cutoff from 249.5 to 3391.3 seconds. The sweep re-scores ten fixed synthetic worlds and evaluates no changes in dispatch decisions.

Regenerate just this [analysis](evidence/robustness.json) with `sh run.sh robustness`. The [calculation](scripts/robustness.py) and [tests](tests/test_robustness.py) accompany the results. Run `sh run.sh evidence` for both the original pilot and the follow-up. Use `git diff --exit-code -- evidence` to check the regenerated records.

Reproduce the model comparison with `sh run.sh model`. Use `sh run.sh robustness` for sensitivity analysis. The [extension](evidence/extension.json), [integration checks](evidence/integration.json) and [assumption checks](evidence/domain-check.json) record different parts of the audit. Read the [public baseline and citation notes](docs/release.md) before interpreting them.
