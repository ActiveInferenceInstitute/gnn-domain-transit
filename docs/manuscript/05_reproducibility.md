# Reproducibility

## Held-out comparison

The preassigned contrast in [@fig:panel7] averages the within-world difference `forecast_hold` minus `nominal_hold`. The endpoints measure accrued passenger-seconds per world. The ordered ledgers retain ties and the scores of the alternative policies. Apparent differences across the opening figures and this comparison may reflect different environments or different outcome definitions. Held-out worlds use a shorter 525-second published cadence and an 80-second jitter bound; development worlds use 600 seconds and 55 seconds. The paired forecast-minus-nominal contrast is −35.72 passenger-seconds (SE 42.89), with 112 ties and 16 separating worlds; the nominal-successor ablation differs from the forecast in three worlds with a contrast of +0.09 (SE 6.74). All four arm means appear in [@fig:panel7].

![Mean accrued passenger-seconds per world across 128 held-out worlds for the four forecast-control arms. Lower values are preferred. The first two rows form the paired comparison, and the nominal-successor ablation isolates the forecast input from the corrected accounting and count model.](figures/panel-7.png){#fig:panel7 width=94% fig-alt="Held-out arm means in accrued passenger-seconds per world across 128 worlds: nominal hold 30152, forecast hold 30116, headway 31650, nominal successor 30116; paired forecast minus nominal contrast −35.7 with SE 42.9, 112 ties; lower is better."}

## Evidence and proof scope

Use Python 3.14 or 3.15 from the repository root. Run `sh run.sh quick` for receipt integrity and two world replays. Run `sh run.sh evidence` to evaluate both environments and the earlier controls. The independent examples and proposed field checks are documented in `docs/generative.md`. The paired contrasts and their denominators are stored in `evidence/generative.json`. Join the trial and evaluator ledgers on phase and seed. Each scenario defines a controlled population. The results cannot estimate variability across choices of simulator.

The versioned GNN reader [@gnnsoftware], ontology export [@ontologyvfive] and finite-law routines [@fepsoftware] are authenticated locally. The round-trip check binds the numerical settings and declared roles in `models/v2.gnn.md` to the experiment. A valid graph can still omit a causal dependency. The Lean module `formal/Domain.lean` states the assumptions of the mathematical results. Its proofs cover the stated identities and implications. Simulation accuracy, implementation fidelity and correspondence with observations require separate checks.

The separate comparison of experiments [@blackwell1953] prices a degraded report for logarithmic prediction. Its units are nats. Policy rankings under other losses require their own evaluation. The companion guide gives the derivations and the separate proofs. The implementation of each control remains in this repository. A local rendering environment and the separate proof environment are required only for those additional checks.

The manuscript's formal blocks are authored in portable fenced-Div syntax without hand-typed numbers. The renderer assigns numbers in reading order and resolves `[@kind:key]` references identically in the PDF, web HTML and offline HTML. Display equations carry stable `{#eq:key}` labels and are numbered by the same reading order; `scripts/number_equations.py` checks that every display is labelled and that labels are unique. The statements in [@prop:transit-successor-expectation] and [@prop:nominal-gross-bias] correspond to Lean theorems in `formal/Domain.lean`; [@prop:transit-caught-hold] matches the focal-hold identity in `formal/Domain.lean` and the conditional boundary in `formal/Integrated.lean`; [@prop:recovery-penalty] follows from the floor term in [@eq:recovery-delay] and is exercised by the extension tests; [@ex:seed17-hold] is a worked example traceable to `evidence/pilot.json`.

## Replaying the paired studies

The GNN graph binds parameters and routes observations. Python operators implement the dynamics. For potential future readings, the policy enforces timed access. A valid graph alone cannot establish that timing is correct.

Run `sh run.sh full` to replay the controls and both studies. The identities in `formal/Paired.lean` have a separate Lean check. Implementation fidelity and empirical validity require additional evidence.

The 512-label prospective protocol is checked with `sh run.sh round verify --all`; the reference ledger is compared across engines with explicit sample selection. The study folders contain the registered protocol, design, intervention, GNN model, operators and validation code. Registered primary and secondary outcomes are read from `evidence/public-summary.json`; exploratory two-factor grids and margins are stored under `exploratory/` and never replace the registered primary estimate.

## Posterior replay

The paired inference record (`evidence/inference.json`) preserves the arm order, phase counts, predictive probabilities and seed-level shift summaries. The shared implementation uses the Python standard library. The distribution includes separately audited JAX and RxInfer runs, together with their software versions and numerical tolerances. Run `sh run.sh inference primary --sample historical` and repeat with `second`. The optional native engines are described in `README.md`; they require a configured CPU JAX environment or Julia with pinned RxInfer dependencies and are not needed for the standard-library check.

## Reproducing the independent comparison

Run the two independent experiments with `sh run.sh validate --all`. Use `sh run.sh study primary --backend jax` for a batched policy replay or `sh run.sh inference second --sample validation --backend rxinfer` for a fresh factor-graph fit. The study folders contain the protocol and random draw. The two validation ledgers and development diagnostics are stored separately. Mathematical obligations and their assumptions are indexed in `formal/obligations.json`, and the integrated decision obligations in `formal/integrated-obligations.json`.

The additional Lean checks address rider conservation and waiting area. The ontology bridge resolves the hidden state, observation and action roles. Outcome denotes the evaluator output in the executable study graph. The ontology bridge leaves that role undeclared. The paired comparison between a report channel and a comparator channel also links to `formal/PairedRisk.lean`, which proves conditional net-contrast, decision-boundary and paired-shift identities; these are algebraic checks on fixed finite laws, not empirical validation.

## Public protocol and evidence

Access the [public repository](https://github.com/ActiveInferenceInstitute/gnn-domain-transit). The paper uses simulated observations. The original controls, independent validation and prospective protocol have different draw records and must be analyzed separately. Results include ties and adverse comparisons. The DOI on the cover identifies this preprint. The public repository retains a dated copy of the original reservation.

The [registration commit](https://github.com/ActiveInferenceInstitute/gnn-domain-transit/tree/d07f6734d84f229a51964ff8cdd0792767e321f3) fixes both protocols. Run `sh run.sh round verify --all` to regenerate the public paired ledgers. Select `--sample registered` for posterior inference. A separate JAX replay checks actions against the reference policy. RxInfer fits the decisive and conditional rates for each setting. A conditional rate with no decisive outcomes retains its prior.

## Evidence file mapping

The mapping in [@tbl:evidence-map] covers the retained evidence files to the claims, displays and formal context in the manuscript. Earlier samples and registers are never pooled; in particular, the 10-world development pilot, 64/128-world generative forecast comparison, 64-world recovery extension, 504-cell exact grid, 512-label independent validation and 512-label prospective protocol have separate denominators.

| Evidence file | What it records | Used for |
|:--|:--|:--|
| `evidence/public-summary.json` | Prospective 512-label paired gains, wins, ties, losses, changed actions and recovery endpoints for both studies | Primary Results table [@tbl:prospective] and [@fig:evidence] |
| `evidence/pilot.json` | Ten matched development worlds, per-world policy totals, paired rider waits, separate seed-17 replay and four plates | Development pilot [@tbl:pilot], plates [@fig:panel1]–[@fig:panel4] and [@ex:seed17-hold] |
| `evidence/robustness.json` | Unresolved-journey penalty sweep and leave-one-world-out tie thresholds | Penalty table [@tbl:penalty] and [@fig:panel5] |
| `evidence/extension.json` | 64-world recovery-adjusted totals, cohort deltas, bootstrap intervals and recovery plot data | Recovery table [@tbl:recovery], [@fig:panel6], [@def:recovery-delay] and [@prop:recovery-penalty] |
| `evidence/generative.json` | Held-out and development forecast-control arms, recovery-adjusted scores, microcase and spec | Forecast table [@tbl:generative], [@fig:panel7] and Methods |
| `evidence/model-study.json` | Message-shift sensitivity summary and per-world rows | Timing table [@tbl:timing] and controlled-error interpretation |
| `evidence/domain-check.json` | 504-cell perfect-forecast grid summaries and witnesses | [@prop:transit-caught-hold], [@prop:nominal-gross-bias] and perfect-forecast Results |
| `evidence/primary.json`, `evidence/second.json` | Original 64/128-pair paired study rows and summaries | Tables [@tbl:paired-transfer] and [@tbl:paired-headway], [@fig:paired] |
| `evidence/validation-summary.json`, `evidence/validation-primary.json`, `evidence/validation-second.json` | Independent 512-label validation summaries, endpoints and beta-shape prior sensitivity | Validation table [@tbl:validation], [@fig:paired] and beta-shape sensitivity |
| `evidence/inference.json` | Paired moments, predictive probabilities and seed-level shifts for the original paired studies | Posterior table [@tbl:challenge] |
| `exploratory/primary.json`, `exploratory/second.json`, `exploratory/margins.json` | Post hoc two-factor grids and omission/recovery margins | [@tbl:sensitivity-transfer], [@tbl:sensitivity-headway], [@fig:sensitivity] and margin thresholds |
| `evidence/acquisition.json`, `evidence/report-market.json` | Optional sensing sweep and finite report-pricing scenarios | Optional sensing null control and information-value discussion |
| `formal/Domain.lean`, `formal/Paired.lean`, `formal/PairedRisk.lean`, `formal/Integrated.lean`, `formal/obligations.json`, `formal/integrated-obligations.json` | Conditional Lean statements, assumptions and source bindings | Formal blocks and proof-scope statements |

: Evidence-to-claim map. Each file has its own sample, settings and measurement unit; files from different samples are not pooled. {#tbl:evidence-map}

## Sensitivity analysis and source access

Use [the versioned source](https://github.com/ActiveInferenceInstitute/gnn-domain-transit/tree/v2026.12.23) to reproduce the figures. The `exploratory` directory records the additional analysis. The [formal checks](https://github.com/ActiveInferenceInstitute/gnn-research/tree/v2026.12.23.1/formal/recovery-check) separate calculations on recorded scores from conditional statements proved in Lean. The earlier experiments retain their own labels, protocols and numerical checks.

To regenerate the figures, captions, registry and cover metadata, run the renderer environment's Python on `scripts/illustrate.py`; it reads the JSON evidence at generation time and rewrites `docs/manuscript/figures/figure_registry.json`, the chapter image lines, the plate markdown and `docs/manuscript/config.yaml`. The cover graphical abstract, four frontmatter plates, in-text panels, evidence forest, design schematic and exploratory sensitivity figure are all deterministic and offline. The serialized build command `sh run.sh paper` additionally runs `scripts/register.py`, equation checks, the renderer stages and `scripts/offline.py`. The offline HTML embeds each image and converts math to portable MathML while preserving the same formal-block and equation numbering as the PDF.

## Authorship and AI assistance

Daniel Ari Friedman is the named author. Codex and Sol assisted with code, numerical analysis, formalization, literature review, figures and writing. This is a preprint. The computational checks do not constitute independent peer review.
