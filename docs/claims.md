# Claim trace for the terminal-recovery extension

- Gavriilidou and Cats (2019), Sections 3.2.1 and 3.2.2, account for passengers held aboard, waiting riders, and waits after denied boarding. Their network and control use a downstream prediction horizon. The extension uses a single interchange and a frozen terminal queue to isolate the missing wait. [Publisher-version copy](https://pure.tudelft.nl/ws/portalfiles/portal/46632176/23249935.2018.1458757.pdf)
- [extension.py](../scripts/extension.py) reruns the original event simulator with common worlds, joins passenger records by ID, verifies summed waits against the public interchange ledger, and applies the same route-specific recovery service to both arms. [test_extension.py](../tests/test_extension.py) checks FIFO rank, distinct route capacity, and the offset identity on a hand-worked example.
- The 64-world cohort decomposition, mean unresolved contrast, and recovery intervals derive from [extension.json](../evidence/extension.json) under `cohort_mean_deltas`, `mean_unresolved_delta`, `accrued_bootstrap_95`, and `recovery`. The ten-world penalty crossing and the shifted forecaster results trace to [robustness.json](../evidence/robustness.json) and [model-study.json](../evidence/model-study.json).
- Recovery continues only the frozen riders' wait through boarding. It uses no post-cutoff demand, post-cutoff vehicle travel times, empirical forecast errors, or new recovery-vehicle costs. The bootstrap describes the stated generator and treatment pair.

- The perfect-forecast grid in [domain-check.json](../evidence/domain-check.json) records 20 cost-increasing chosen holds at a 550-second realized successor interval and 15 zero-saving holds at 600 seconds. [domain_check.py](../scripts/domain_check.py) reruns the simulator and checks each forced-hold ledger against the algebra in [Domain.lean](../formal/Domain.lean). Run `python3.15 scripts/domain_check.py` and `python3.15 -m unittest discover -s tests -p test_domain_check.py`. The matched oracle assumes fixed successor service and no local queue.

## Binding the formal and numerical controls

Read [the exact domain statements](../formal/Domain.lean) alongside [the domain experiment](../evidence/domain-check.json), its [implementation](../scripts/domain_check.py) and [tests](../tests/test_domain_check.py). The proof obligation and the reproducible numerical comparison have different scopes.

The [price and classification comparison](../evidence/report-market.json) comes from [the finite experiment](../scripts/report_market.py), with [negative controls](../tests/test_report_market.py). [ReportMarket.lean](../formal/ReportMarket.lean) treats supported decoders under a finite prior. [PaidRead.lean](../formal/PaidRead.lean) handles the single reading and the inclusion of fixed plans. [Blackwell (1953)](https://doi.org/10.1214/aoms/1177729032) supplies the comparison-of-experiments context. The publication metadata and DOI were cross-checked against the local benchmark bibliography and the FEP Formal bibliography. The particular swap kernel, price rule and measurements are local derivations.

## Generative study

Does forecasting the successor departure change the passenger-time value of a hold?

The [study protocol](generative.md) specifies the estimand and an independent small example. The [matched results](../evidence/generative.json) bind the settings, implementation, two ledgers and split-level summaries. The contrast is forecast hold minus nominal hold. Synthetic interchange with fixed successor schedules, independent arrival jitter and no downstream response.

## Reframed manuscript claims and new formal blocks

- **Prospective primary and secondary claims.** The registered prospective comparisons in [public-summary.json](../evidence/public-summary.json) replace no earlier record; they are reported separately from the 10-world development pilot, 64/128-world generative forecast control, 64-world recovery extension, independent validation and exact grid. The transfer stress mean gain is 4.336 passenger-seconds per interchange (paired SE 1.164; 512 pairs; 18 wins, 493 ties, 1 loss); restoration raises it by 7.041 (SE 2.040). The corridor stress mean gain is −1,618 passenger-seconds per corridor (SE 225.1; 170 wins, 342 losses) with recovery gap deviation −84.47 (SE 1.341). Tests `tests/test_publication.py::test_sensitivity_bindings` and `tests/test_edition.py` bind the retained evidence and prohibited cross-sample pooling.
- **Definition `def:dispatcher-information`** ([methods](../docs/manuscript/02_methods.md)) formalizes the decision view already enforced by `tests/test_generative.py::test_future_actual_arrival_cannot_influence_first_decision` and the interchange replay. It excludes future arrivals, individual plans, unreleased messages and evaluator records.
- **Proposition `prop:nominal-gross-bias`** is grounded in `Domain.lean::nominal_gross_bias` and the witness values in [domain-check.json](../evidence/domain-check.json): with nominal headway 600 s, realized successor 550 s, hold 30 s and one caught transfer, the gross heuristic reports 30 passenger-seconds while the realized ledger changes by −50 passenger-seconds, an overstatement of 80 matching $G[(N-S)+h]$.
- **Example `ex:seed17-hold`** is a worked trace of [pilot.json](../evidence/pilot.json) `separate_replay`: 3 caught riders × 525 s saved − 15 incumbents × 60 s = 675 passenger-seconds saved, with missed connections (8) and unresolved journeys (16) unchanged.
- **Visual claims.** The cover graphical abstract, four frontmatter plates, in-text panels, [design](figures/design.png), [evidence](figures/evidence.png) and [sensitivity](figures/sensitivity.png) figures are generated deterministically by `scripts/illustrate.py` from `evidence/public-summary.json`, `evidence/pilot.json`, `evidence/robustness.json`, `evidence/extension.json`, `evidence/generative.json` and `exploratory/*.json`. The exploratory two-factor interactions (−5.127, SE 1.678; −2,133.8, SE 45.054) remain post hoc and are not independent replications.

## New verified references

- Hickman (2001), *An Analytic Stochastic Model for the Transit Vehicle Holding Problem*, Transportation Science 35(3):215–237, DOI 10.1287/trsc.35.3.215.10150 (verified via Crossref).
- Delgado, Munoz and Giesen (2012), *How much can holding and/or limiting boarding improve transit performance?*, Transportation Research Part B: Methodological 46(9):1202–1217, DOI 10.1016/j.trb.2012.04.005 (verified via Crossref).
- Ibarra-Rojas, Delgado, Giesen and Muñoz (2015), *Planning, operation, and control of bus transport systems: A literature review*, Transportation Research Part B: Methodological 77:38–75, DOI 10.1016/j.trb.2015.03.002 (verified via Crossref).
