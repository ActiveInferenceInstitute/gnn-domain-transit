# Claim trace for the terminal-recovery extension

- Gavriilidou and Cats (2019), Sections 3.2.1 and 3.2.2, account for passengers held aboard, waiting riders, and waits after denied boarding. Their network and control use a downstream prediction horizon. The extension uses a single interchange and a frozen terminal queue to isolate the missing wait. [Publisher-version copy](https://pure.tudelft.nl/ws/portalfiles/portal/46632176/23249935.2018.1458757.pdf)
- [extension.py](../scripts/extension.py) reruns the original event simulator with common worlds, joins passenger records by ID, verifies summed waits against the public interchange ledger, and applies the same route-specific recovery service to both arms. [test_extension.py](../tests/test_extension.py) checks FIFO rank, distinct route capacity, and the offset identity on a hand-worked example.
- The 64-world cohort decomposition, mean unresolved contrast, and recovery intervals derive from [extension.json](../evidence/extension.json) under `cohort_mean_deltas`, `mean_unresolved_delta`, `accrued_bootstrap_95`, and `recovery`. The ten-world penalty crossing and the shifted forecaster results trace to [robustness.json](../evidence/robustness.json) and [model-study.json](../evidence/model-study.json).
- Recovery continues only the frozen riders' wait through boarding. It uses no post-cutoff demand, post-cutoff vehicle travel times, empirical forecast errors, or new recovery-vehicle costs. The bootstrap describes the stated generator and treatment pair.

- The perfect-forecast grid in [domain-check.json](../evidence/domain-check.json) records 20 cost-increasing chosen holds at a 550-second realized successor interval and 15 zero-saving holds at 600 seconds. [domain_check.py](../scripts/domain_check.py) reruns the simulator and checks each forced-hold ledger against the algebra in [Domain.lean](../formal/Domain.lean). Run `python3.13 scripts/domain_check.py` and `python3.13 -m unittest discover -s tests -p test_domain_check.py`. The matched oracle assumes fixed successor service and no local queue.

## Binding the formal and numerical controls

Read [the exact domain statements](../formal/Domain.lean) alongside [the domain experiment](../evidence/domain-check.json), its [implementation](../scripts/domain_check.py) and [tests](../tests/test_domain_check.py). The proof obligation and the reproducible numerical comparison have different scopes.

The [price and classification comparison](../evidence/report-market.json) comes from [the finite experiment](../scripts/report_market.py), with [negative controls](../tests/test_report_market.py). [ReportMarket.lean](../formal/ReportMarket.lean) treats supported decoders under a finite prior. [PaidRead.lean](../formal/PaidRead.lean) handles the single reading and the inclusion of fixed plans. [Blackwell (1953)](https://doi.org/10.1214/aoms/1177729032) supplies the comparison-of-experiments context. The publication metadata and DOI were cross-checked against the local benchmark bibliography and the FEP Formal bibliography. The particular swap kernel, price rule and measurements are local derivations.

## Generative study

Does forecasting the successor departure change the passenger-time value of a hold?

The [study protocol](generative.md) specifies the estimand and an independent small example. The [matched results](../evidence/generative.json) bind the settings, implementation, two ledgers and split-level summaries. The contrast is forecast hold minus nominal hold. Synthetic interchange with fixed successor schedules, independent arrival jitter and no downstream response.
