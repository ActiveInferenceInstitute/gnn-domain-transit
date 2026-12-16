# Interpretation of the original control

The new forecast policy changes several components of dispatch together. The isolated successor intervention rarely changes the selected hold in the generated worlds, so the forecast bundle's mean difference gives little evidence about the timetable forecast itself. The held-out comparison also changes schedule spacing and jitter together. The algebra in [@prop:transit-successor-expectation] describes a focal hold at fixed counts. The full-world comparison is sensitive to arriving riders, queue competition, downstream censoring within the site, and the discreteness of the hold menu.

For an empirical follow-up, freeze routes and service days before scoring, with an explicit holdout by schedule regime. Record only messages actually released before the decision, published next-trip information and its revision time, realized boarding and departure clocks, independently reconstructed wait and recovery, and missing or unenrolled trips. Assess ETA and count calibration in development service. Compare candidate holds and a fixed baseline either by prospective matched random assignment or a replay with an independently validated transition and demand model. Use service days or disruption clusters as the pairing unit, retain runs with unresolved riders, and report cohort and tail outcomes with accrued and recovery-adjusted totals. The current synthetic uncertainty describes variation across these generators.

## Scope of the earlier controls

Recovery service makes the unresolved-journey assumption operational. A fixed fee per unfinished journey prices each stranded rider equally. A capacity-constrained continuation can charge additional headways on one route while the other queue clears immediately. This experiment examines the waiting time that the added departures would create and leaves the original dispatch behavior in place. If operators anticipated recovery service before dispatch, their connection-holding incentives could change. The recovered-delay comparison also omits downstream riding time, new post-cutoff arrivals, and the operating cost of supplying the recovery fleet. The 64-world results establish sensitivity within the stated synthetic scenarios.

For this development fixture, total delay favors transfer-aware dispatch and journey resolution favors headway dispatch. The service-end treatment affects the comparison between those policies. Headway dispatch and transfer-aware dispatch exchange rank across the tested penalties for an open journey. The omission analysis shows how much that penalty boundary depends on which development worlds are included. If actual service after closing can be observed, a follow-up could extend the ledger to the next available departures and measure extra waits for unresolved riders, then ask whether the mean ranking survives within matched worlds. A capacity-constrained recovery vehicle would need to appear in both policy ledgers.

The paired design controls demand and vehicle variation within the simulator. Policy choices affect later queue lengths even with identical input realizations. Individual riders share buses and compete for seats, so a rider-level comparison alone would exaggerate the number of independent observations. The ten worlds serve as a diagnostic for the implementation and the chosen fixture. There is no uncertainty estimate for a target population, and no service data were used for calibration.

Nominal ready-time errors are independent and symmetric. The reported passenger counts are clipped to feasible bounds. The common timing shift produces an asymmetric response. An early forecast can make an immediate departure appear sufficient, reducing the estimated benefit of holding. A late forecast can move the same group beyond the available hold window. Either change can remove a hold, and a changed queue can affect later choices. The measured reversal warrants checking the sign of timing errors in addition to their absolute size. The common bias and total blackout do not model intermittent loss or traffic-dependent errors. The observed transfer count can approximate a destination-specific forecast in this two-route layout because there is one possible counterpart route. Transfer volume in a larger network would require its own observation model and validation. Fixed departure-time boarding and a deterministic walking interval exclude variable door dwell, accessibility needs, standing capacity and walking speed differences. Holds do not propagate to upstream feeder arrivals, later trips or downstream stop users. Extending the horizon or adding subsequent service could also change the ranking by resolving journeys now censored at closing.

Capped local holds constrain added delay to a minute per bus decision. Passenger waits can still stretch to headway scale and beyond. A future evaluation would freeze independent world seeds and vary demand and topology, compare policies under matched information and query budgets, and report paired uncertainty around delay, tail waits and unresolved counts. A live use claim would also require forecast assessment and evidence of downstream and accessibility effects.

Perfect knowledge of readiness and group size leaves a timing error in the objective whenever nominal and realized successor intervals differ. Even when they agree, comparing a caught rider's wait on the held bus with a full headway overstates the saving by the hold duration. The exact stress grid isolates this accounting term and the seat competition at the departure boundary. The comparator knows the realized departure ahead of time and serves as a diagnostic of the original decision rule. Its exact gains rely on an unchanged successor and do not measure outcomes if both buses, the next interchange or passenger rerouting respond to the hold.

# Two linked experiments

The first experiment isolates a mechanism in the original problem. The second asks a distinct question with a new observation and decision model. Both use synthetic worlds. The development sample comprises 64 seeds. Two held-out settings reuse 128 new seeds, so estimates across these settings are dependent. Each contrast uses a single paired difference per world. A world containing multiple agents, events or factorial cells contributes one observation.

## Transfer holding with uncertain successor service

A short hold can avoid missed transfers, but its value depends on when an alternative bus actually leaves and whether it still has seats. The simulated interchange repeats a receiving departure followed by a limited-capacity successor. Riders carried over from an earlier cycle board before newly arriving transfers. At each decision the dispatcher knows the through load, the size and readiness time of the incoming group, and the current queue. The successor departure is drawn from two possible gaps. A binary message imperfectly predicts which gap will realize. The realized gap enters the event ledger only after the holding choice.

$$
G(h,s)=n_c(s-h)-n_i h
$$ {#eq:m11f176ab9acc}

Without capacity spill, the gross delay saving from a hold of length $h$ is $G$ for $n_c$ newly caught riders, $n_i$ riders already committed to departure, and a successor gap $s$. Capacity changes who boards at each departure and can leave riders for the next cycle. Both policies account for these queues with a common continuation estimate. The nominal arm uses a fixed successor gap, while the forecast arm updates the two-point gap distribution from the message and computes expected holding loss. The two arms can leave immediately or apply the same fixed hold.

Each comparison uses the same rider counts, readiness, and successor draws. The development condition gives dispatch weak messages, and the mechanism condition raises their accuracy. Stress reduces the available seats and increases transfer loads, testing how persistent spill changes the response to successor timing. We score accrued passenger time and record the additional time required for terminal clearance. The simulator assumes accurate feeder readiness and omits downstream vehicle responses. An empirical validation would join departure and load observations with timestamped archived dispatch messages, recalibrate their error distributions on earlier service days, and compare holds under a capacity-preserving randomized decision rule on held-out days. Queue counts would have to follow both riders who board and riders who stay behind. [@gavriilidou2019]

### Paired estimates

The comparator is nominal gap. The proposed rule is forecast gap. The score measures accrued passenger-seconds per interchange episode, with lower scores preferred. The difference subtracts the comparator from the proposed rule. The last column counts identical scores.

| Setting | Worlds | Comparator | Proposed | Difference | Paired SE | Ties |
|:---|---:|---:|---:|---:|---:|---:|
| Development | 64 | 9205 | 9200 | -5 | 3.507 | 62 |
| Mechanism | 128 | 1.278e+4 | 1.275e+4 | -22.73 | 7.813 | 102 |
| Stress | 128 | 5.687e+4 | 5.687e+4 | -2.148 | 1.526 | 126 |

The stress contrast is imprecise relative to its distance from zero. The proposed rule improves the score in 2 stress worlds and worsens it in 0. Stored decision records differ in 2 worlds. The recovery measure is defined as follows. Additional passenger-seconds needed to clear the terminal queue. Its stress means are 2.355e+4 for the comparator and 2.355e+4 for the proposal.

A shared transfer readiness is known, and successor vehicles follow exogenous service times.

## Headway regulation under dwell feedback

An uneven bus headway can become self-reinforcing as a late bus finds more waiting riders, boards for longer, and increases the separation ahead of it. The following bus faces lighter platform demand and can close the gap. We represent this mechanism on a corridor with no overtaking and a constant fluid arrival rate at each platform. Each bus incurs a stochastic segment running time before entering the stop. Its dwell increases with the number of passengers who have accumulated since the previous departure. The dispatch decision follows the computed base dwell. Timetable holding targets the published departure, while headway holding targets one nominal interval after its predecessor. Both hold within the same cap, and both obtain current arrival and predecessor departure timestamps.

$$
W(g)=\int_0^{g}\lambda u\,du=\frac{\lambda g^2}{2}
$$ {#eq:m4b22549c2168}

In the fluid queue, (W(g)) gives the waiting area inside an interval (g) between departures at arrival rate (lambda). The cost sums these areas over a fixed evaluation window, counts accrued waiting for the remaining platform queue, and charges hold time to riders already aboard. A separate headway recovery diagnostic measures mean absolute deviation of internal gaps from the nominal cadence. A local equalization can reduce the two adjacent waiting triangles, while repeated holds can propagate lateness at the ends of the corridor or impose additional onboard costs.

We pair running-time disturbances across policies, compare low and moderate disturbance conditions, and stress the mechanism with both greater running-time variation and stronger dwell feedback. This design anticipates smaller internal gap errors under headway regulation while leaving the overall passenger-time benefit open. The fluid demand law, fixed through load and reference boundary departure simplify crowding and service recovery. An empirical test should estimate dwell and boarding sensitivity on earlier route days, freeze parameters, and use instrumented vehicles to obtain arrival, door and departure times on held-out route days. The key comparison would pair headway outcomes with time costs for both platform and onboard riders. [@berrebi2018]

### Paired estimates

The comparator is timetable hold. The proposed rule is headway hold. The score measures platform and holding passenger-seconds per corridor, with lower scores preferred. The difference subtracts the comparator from the proposed rule. The last column counts identical scores.

| Setting | Worlds | Comparator | Proposed | Difference | Paired SE | Ties |
|:---|---:|---:|---:|---:|---:|---:|
| Development | 64 | 3.226e+4 | 3.337e+4 | 1111 | 92.13 | 0 |
| Mechanism | 128 | 3.682e+4 | 3.797e+4 | 1150 | 192.2 | 0 |
| Stress | 128 | 1.235e+5 | 1.253e+5 | 1733 | 434.5 | 0 |

Under stress the mean favors the comparator. The proposed rule improves the score in 37 stress worlds and worsens it in 91. Stored decision records differ in 128 worlds. The recovery measure is defined as follows. Mean absolute deviation of internal departure gaps from the nominal headway. Its stress means are 129.4 for the comparator and 45.4 for the proposal.

One corridor with fluid arrivals, a reference departure and no overtaking omits network responses.

## Interpreting the contrasts

In [@fig:paired], a positive value favors the proposed policy after orienting each outcome to its preferred direction. Intervals describe Monte Carlo uncertainty under each specified generator. Reusing a seed across settings need not preserve every draw when program branches change. The intervals do not address model misspecification, repeated comparisons or uncertainty about real population parameters. A tie in a finite simulation leaves open differences on other histories.

![Squares show the original 128 pairs and circles the 512 new pairs. Whiskers extend 1.96 paired standard errors either side of each mean. Panels use separate scales.](figures/paired.png){#fig:paired width=100% fig-alt="Original and independently generated estimates under mechanism and stress. Positive differences favor the proposed rule."}

## How the advantage changes under stress

A score improvement counts as a win. We estimate the chance of a decisive pair and, conditional on a difference, the chance of a win. Both probabilities have independent symmetric beta priors with half-unit shapes. The table gives the posterior predictive probability of a win in a fresh simulation under each setting. When every pair ties, the conditional win probability stays at its prior.

For the magnitude comparison we orient each score difference $g$ so positive favors the proposal. We keep the same seed label $i$ across the two settings and calculate

$$
s_i=g_{i,\mathrm{stress}}-g_{i,\mathrm{mechanism}}.
$$ {#eq:md0883ca386be}

Shift is the mean of these changes in each study’s own score units. SD is the posterior standard deviation of the mean under uniform simplex weights on the observed seed labels. It describes sensitivity to their relative weights and cannot capture outcomes absent from the simulations.

| Study | Mechanism | Stress | Shift | SD |
|:---|---:|---:|---:|---:|
| Transfer | 0.1864 | 0.01615 | −20.59 | 7.553 |
| Headways | 0.305 | 0.2896 | −582.6 | 465.9 |

The transfer rule has fewer opportunities to save time under stress. The headway policy can improve spacing and still impose additional passenger time. These outcomes require separate welfare weights. A passenger-level check should reconstruct denied boardings and the next usable departure instead of treating arrival at the platform as completed travel.

JAX computes the paired moments and predictive probabilities [@jaxteam]. RxInfer independently fits both probability factors [@bagaev2023]. Both use the same outcome records. Agreement checks the computations, while the simulation assumptions require separate validation.

# Independent validation

The interchange gain was concentrated in a few episodes. Headway regulation increased total passenger cost in this corridor despite its local spacing objective. In the following table, study I measures passenger-seconds per interchange and study II measures passenger-seconds per corridor. A positive gain favors the proposed policy. Each row has 512 paired comparisons. SE denotes the Monte Carlo standard error.

| Study and setting | Gain | SE | Wins | Ties | Losses |
|:---|---:|---:|---:|---:|---:|
| I · mechanism | 15.99 | 3.849 | 89 | 411 | 12 |
| I · stress | 4.131 | 0.9909 | 17 | 495 | 0 |
| II · mechanism | -1422 | 96.59 | 130 | 0 | 382 |
| II · stress | -1603 | 227.5 | 159 | 0 | 353 |

## Study I. Transfer holding with successor uncertainty

Daganzo and Anderson derived holding limits using arrival and passenger estimates and their uncertainty [@daganzo2016]. We restrict the dispatcher to two hold durations and represent the successor gap with two possible values. Tracking riders who miss both departures makes the persistence of unserved demand measurable under this restricted policy.

The independent simulator assigns separate random streams to the successor gap, message error, transfer time, group size and through load. To evaluate waiting time, a second implementation records one absolute arrival timestamp for each transferring rider. It boards the oldest eligible riders at each departure. At the episode boundary, the number admitted must equal the number boarded plus the number still waiting. Through riders incur the holding time on their vehicle.

This ledger gives two complementary accounts. Accrued cost counts transfer waiting only to the episode boundary. The extended account adds the cost of emptying the remaining queue, using the nominal first departure and the prescribed spacing between subsequent departures. Development draws cross message accuracy with successor capacity. A difference between the two accounts would indicate that some apparent gains consist of moving waits beyond the scoring horizon.

A field evaluation would reconcile arrival counts, successful boardings and riders denied entry against independent observations of the residual queue. Calibrate message accuracy by service period. Hold out complete interchange days and follow the final waiting cohort to departure so that the clearance assumption can be assessed directly.

Stress changed the mean gain by -11.86 (paired SE 3.977). The complete policy outputs differed in 101 mechanism worlds and 17 stress worlds. The recovery endpoint was additional passenger-seconds needed to clear the terminal queue. Its proposed-minus-comparator contrast was 0 under the mechanism and 0 under stress.

Changing the symmetric beta shape from one half to one changed the predicted probability of a stress win from 0.03317 to 0.03318.

## Study II. Headway holding against demand-induced bunching

Daganzo analyzed how real-time headway information at control points can reduce the schedule slack needed to limit variation in spacing [@daganzo2009headway]. In our corridor, a smaller gap error may require additional waiting for through passengers. Reporting platform and onboard costs separately reveals whether the gain in regularity justifies those holds under the stated demand law.

The independent generator draws an entire trip for each vehicle before grouping its running times by stop. The second evaluator follows each vehicle from origin to destination and records its departures alongside those of its predecessor. This route through the calculation preserves the two constraints on dwell start, completion of the preceding segment and clearance by the bus ahead. Boarding demand is determined at that instant.

For a constant arrival rate, each interval between departures contributes the expected number of arrivals multiplied by half the interval length. The platform ledger ends at a common stop-specific horizon, with the final interval clipped there. The through-passenger ledger counts the full hold even for departures beyond that horizon. Development comparisons separate those two charges and headway error across three dwell sensitivities and two running-time disturbance levels. Removing both feedback and disturbance gives a check on the schedule.

For prospective validation, estimate dwell response from measured boardings and door times. Reserve separate service days to compare observed headway gaps, waiting areas and holds. Record overtaking, denied boarding and skipped stops, since each would invalidate the ordered fluid approximation.

Stress changed the mean gain by -180.4 (paired SE 200.7). The complete policy outputs differed in 512 mechanism worlds and 512 stress worlds. The recovery endpoint was mean absolute deviation of internal departure gaps from the nominal headway. Its proposed-minus-comparator contrast was -42.33 under the mechanism and -82.94 under stress.

Changing the symmetric beta shape from one half to one changed the predicted probability of a stress win from 0.3106 to 0.3107.

# Prospective replication and sensitivity

We committed each protocol and the executable scoring rules to the public repository before drawing any labels for this replication. We used 512 fresh labels per study. Each label defines a matched comparison under the mechanism and stress settings. A diagnostic run restores one factor in the stress setting to its mechanism value. It shares that label and contributes no extra independent observation.

The primary estimate is the mean gain under stress. A positive gain favors the proposed policy in the study’s own units. Write $g_i(s)$ for the signed gain on label $i$ in setting $s$. If $r$ restores a single factor of the stress setting $s$, the paired sensitivity estimate and its Monte Carlo standard error are

$$
d_i = g_i(r)-g_i(s), \qquad
\bar d=\frac{1}{n}\sum_i d_i, \qquad
\mathrm{SE}(\bar d)=\sqrt{\frac{\sum_i(d_i-\bar d)^2}{n(n-1)}}.
$$ {#eq:pairedrestore}

The effect in [@eq:pairedrestore] measures how the policy comparison changes. A positive value can arise even when both policies deteriorate. Parentheses below give paired standard errors. A tie means equal utility on one label. The last column counts ties on which the full reference outputs differ, including differences in reported probabilities.

## Transfer holding with successor uncertainty

How much does capacity on the next service determine the value of holding this one? The diagnostic changes `successor_capacity` from 4 to 8. We measure gain in accrued passenger-seconds per interchange episode.

| Setting | Gain (SE) | Wins | Ties | Losses | Changed ties |
|:---|---:|---:|---:|---:|---:|
| Mechanism | 10.58 (4.379) | 84 | 410 | 18 | 0 |
| Stress | 4.336 (1.164) | 18 | 493 | 1 | 0 |
| Restored | 11.38 (2.14) | 54 | 452 | 6 | 0 |

Stress minus mechanism was −6.24 (4.497). Restoration minus stress was 7.041 (2.04). The recovery endpoint was additional passenger-seconds needed to clear the terminal queue. Its stress difference, proposed minus baseline, was 0 (0).

Restoring capacity on the following service raised the estimated gain of the forecast rule. Most stress episodes tied. The mean benefit depends on the small subset of passengers for whom a service change affects a later connection.

**Decision boundary.** With enough seats and no residual queue, a hold that catches a transfer group reduces passenger time exactly when the group’s saved waiting time exceeds the delay imposed on through riders.

## Headway holding against demand-induced bunching

Does restoring demand alone change the ranking once riders already aboard pay for holding? The diagnostic changes `demand` from 0.105 to 0.06. We measure gain in platform and holding passenger-seconds per corridor.

| Setting | Gain (SE) | Wins | Ties | Losses | Changed ties |
|:---|---:|---:|---:|---:|---:|
| Mechanism | −1325 (98.5) | 126 | 1 | 385 | 0 |
| Stress | −1618 (225.1) | 170 | 0 | 342 | 0 |
| Restored | −1477 (165.8) | 166 | 0 | 346 | 0 |

Stress minus mechanism was −293 (201). Restoration minus stress was 140.9 (168.6). The recovery endpoint was mean absolute deviation of internal departure gaps from the nominal headway. Its stress difference, proposed minus baseline, was −84.47 (1.341).

The headway policy still imposed more passenger time after demand returned to its mechanism value. A closer match to regular gaps does not establish a reduction in total delay when onboard riders wait through a hold.

**Decision boundary.** For two adjacent platform intervals with fixed outer endpoints, shifting the middle departure later reduces total local cost only if the platform saving exceeds the onboard holding cost. Even perfect local spacing can increase total cost.

## Limits of the comparison

The two studies use different labels. The three settings within a study reuse labels, and the paired errors preserve this dependence. The restoration changes one parameter at the stressed values of all others. Its effect can differ at another point in the model. The Lean results establish conditional statements. The matching executable checks test their boundaries on constructed examples. Neither step establishes that the assumed data-generating process holds in the field.


# Exploratory sensitivity of the comparisons

We chose the following diagnostics after examining the registered outcomes. All calculations reuse the public labels. The comparisons describe what happens inside the simulators and supply no independent replication.

## Changing two assumptions together

Write $g_i(a,b)$ for the oriented gain on label $i$. The registered parameter moves from the stressed value $a_0$ to the restored value $a_1$. We repeat that comparison after changing a second parameter from $b_0$ to $b_1$. For each label we calculate

$$
I_i = [g_i(a_1,b_1)-g_i(a_0,b_1)]-[g_i(a_1,b_0)-g_i(a_0,b_0)].
$$ {#eq:twofactors}

The interaction in [@eq:twofactors] has the units of gain. We average it over 512 labels and calculate the standard error from the paired interactions. A small interaction can coexist with different gains throughout the grid. In a sequential simulation the same random stream can yield a different event sequence after the first parameter change.

## Transfer time saved

Does greater successor capacity still help when the service forecast is unreliable?

The proposal `forecast_gap` competes with `nominal_gap`. Gain is measured in accrued passenger-seconds per interchange episode. The two gain columns vary `message_accuracy`.

| Successor capacity | Original 0.85, gain (SE) | Alternate 0.55, gain (SE) |
| --- | --- | --- |
| 4 | 4.3359 (1.1642) | 2.8809 (1.3147) |
| 5 | 6.2988 (1.6087) | 1.3477 (1.9531) |
| 6 | 9.6387 (1.8613) | 6.6992 (1.6482) |
| 7 | 8.8965 (2.1256) | 3.0566 (2.1934) |
| 8 | 11.377 (2.1401) | 4.7949 (2.0795) |

The original endpoint change was 7.041 (2.0398). The alternative change was 1.9141 (2.0854). Their paired interaction was **-5.127 (1.6782)** in the same units.

At the original setting of the second parameter, moving between endpoints changed the released observations for 0 labels, the pair of policy outputs for 333 and the pair of scores for 512. The gain changed for 57 labels. The winning policy switched strictly for 0. A policy output can include a probability even when the terminal action stays the same.

The response to additional successor seats is uneven. At the original forecast accuracy all 512 labels change at least one score, but only 57 change the paired gain. Capacity can reduce both policies’ waiting costs together. A weaker alert makes the endpoint improvement smaller.

## Corridor time saved

Does lower demand favor holding when there are no initial through riders?

The proposal `headway_hold` competes with `timetable_hold`. Gain is measured in platform and holding passenger-seconds per corridor. The two gain columns vary `through`.

| Demand | Original 5, gain (SE) | Alternate 0, gain (SE) |
| --- | --- | --- |
| 0.105 | -1618.3 (225.1) | 3717.4 (208.81) |
| 0.09375 | -1523.1 (220.5) | 3314.6 (203.97) |
| 0.0825 | -1395.5 (213.51) | 2901.1 (196.15) |
| 0.07125 | -1356.9 (195.49) | 2377.6 (177.99) |
| 0.06 | -1477.4 (165.82) | 1724.5 (149.74) |

The original endpoint change was 140.87 (168.6). The alternative change was -1993 (163.62). Their paired interaction was **-2133.8 (45.054)** in the same units.

At the original setting of the second parameter, moving between endpoints changed the released observations for 0 labels, the pair of policy outputs for 512 and the pair of scores for 512. The gain changed for 512 labels. The winning policy switched strictly for 112. A policy output can include a probability even when the terminal action stays the same.

Removing initial through riders reverses the sign of the mean policy comparison at every tested demand. Waiting on the platform and time aboard enter the same passenger-second total. A field evaluation needs through-rider loads and arrival rates at the same stops to interpret the holding rule.

The two cover panels show these gains in their respective units. Bars represent one paired standard error within a cell. A line joins evaluated settings to guide the eye. It does not specify an interpolation law.

## What is recovery worth?

Let $g$ denote mean gain and $r$ the proposed policy’s mean recovery loss minus the baseline’s. A nonnegative weight $t$ converts recovery units into score units. For this hypothetical tradeoff,

$$
U(t)=g-tr,\qquad
(\forall t\geq 0,\ U(t)>0)\ \Longleftrightarrow\ (g>0\ \land\ r\leq 0).
$$ {#eq:recoverysign}

The equivalence in [@eq:recoverysign] follows by testing zero and allowing arbitrarily large weights. Recovery may already contribute to the primary score. The weight measures an additional preference and needs a separate justification before practical use.

## How concentrated is a strict lead?

Orient individual contributions $x_i$ toward the leading arm. For any threshold $z\geq 0$, removing a set $D$ of at most $k$ labels discards a total bounded by

$$
\sum_{i\in D} x_i\ \leq\ kz+\sum_i\max(0,x_i-z).
$$ {#eq:omitpairs}

Each term is at most its capped part plus the positive excess. Sorting contributions from largest to smallest attains the worst removal. We report the smallest prefix that can erase the lead while retaining at least one label. A zero denotes an initial tie. If every pair favors one policy, no such prefix exists. The bound in [@eq:omitpairs] holds regardless of the probability that a particular pair goes missing.

| Setting | Study I omissions | Study II omissions |
|:---|---:|---:|
| Mechanism | 27 | 197 |
| Stress | 17 | 115 |
| Restored | 44 | 135 |

In the transfer study, mean terminal recovery ties in each setting, so adding a recovery charge leaves the proposal’s lead unchanged. In the headway study, the proposed policy reduces gap error while increasing passenger time. It becomes preferable only above approximately 31.56, 19.16 and 22.12 passenger-seconds per second of gap error in the mechanism, stress and restored settings, respectively. Using these thresholds for a decision requires an explicit valuation of gap regularity.

The accompanying Lean development proves the conditional inequalities and checks recorded comparisons. The proofs do not establish field validity or the appropriateness of any recovery weight.

## Who pays for a protected connection?

Real-time control can use passenger data to arbitrate between transfer synchronization and service regularity [@gavriilidou2019]. The two objectives allocate delay to different people. At the interchange a hold can save a group the wait for a later service. On the corridor it immediately charges every passenger already aboard, including those whose destination precedes the point where improved spacing could help.

In the stressed interchange comparison only a small minority of worlds separated the policies. Averages over those worlds would describe selected opportunities and overstate the gain expected at an arbitrary interchange. For the corridor, the headway endpoint improved while the total time score deteriorated. Both observations argue for an accounting of time by passenger group before deciding which controller to deploy.

A prospective evaluation could link vehicle positions, boardings, estimated loads and rejected boardings on later service days. Freeze forecasts before the dispatch decision. Validate predictions of connection success and available space on the following vehicle separately, then reconstruct waiting, riding and denied-boarding time by passenger group. Treat days on the same corridor as clusters because one hold affects subsequent vehicles. An apparent connection benefit that disappears after accounting for pass-ups would favor a capacity explanation. Compare headway rules at matched holding budgets. If the penalty persists on nearly empty vehicles, onboard delay alone cannot explain it. A replay cannot measure passenger responses to a new service pattern, so any deployment claim would still require a prospective comparison.
