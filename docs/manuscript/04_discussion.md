# Discussion

The two studies share a common tension: a control action that protects one group of riders changes departure times for others, and the ledger decides whether that exchange looks like a gain. In the synthetic interchange, a message-updated successor forecast produces a small positive mean passenger-time gain under stress that is concentrated in a few paired worlds and disappears into ties in most. In the corridor, headway holding succeeds at its local spacing objective while increasing total platform and onboard passenger time under every registered prospective setting. The remainder of this section interprets those contrasts, keeps the original and prospective evidence layers distinct, reports exploratory sensitivities and their scope, and states the limitations and falsifiable next tests.

## What the prospective comparisons show

The registered prospective protocol committed each study's protocol and executable scoring rules before drawing 512 fresh labels; each label defines a matched comparison under mechanism and stress, and a diagnostic restoration reuses the label without contributing an extra independent observation. In Study I, stress produced a mean gain of 4.336 passenger-seconds per interchange (SE 1.164; 18 wins, 493 ties, 1 loss). The prevalence of ties is itself a finding: only 19 of 512 labels changed a complete action record, so an average over the decisive pairs would describe selected opportunities and overstate the gain expected at an arbitrary interchange. The mechanism mean was 10.58 (SE 4.379), and restoring successor capacity raised the gain relative to stress by 7.041 (SE 2.040). The recovery endpoint was identical (0, SE 0) across settings because both arms faced the same frozen terminal queues.

For a single-factor diagnostic, write $g_i(s)$ for the signed gain on label $i$ in setting $s$. If $r$ restores one factor of the stress setting $s$, the paired sensitivity estimate and its Monte Carlo standard error are

$$
d_i = g_i(r)-g_i(s), \qquad
\bar d=\frac{1}{n}\sum_i d_i, \qquad
\mathrm{SE}(\bar d)=\sqrt{\frac{\sum_i(d_i-\bar d)^2}{n(n-1)}}.
$$ {#eq:pairedrestore}

The effect in [@eq:pairedrestore] measures how the policy comparison changes. A positive value can arise even when both policies deteriorate. Parentheses in the prospective results give paired standard errors, and a tie means identical scores on one label.

In Study II, stress gave a mean gain of −1,618 passenger-seconds per corridor (SE 225.1; 170 wins, 342 losses) with 512 of 512 complete action records changed. The proposed-minus-comparator change in mean absolute internal departure-gap error was −84.47 seconds under stress (SE 1.341), −41.99 under mechanism (SE 1.044) and −66.80 under restored demand (SE 1.348). Restoring demand changed the mean gain relative to stress by only +140.9 (SE 168.6), and the penalty relative to timetable holding remained −1,477 (SE 165.8). A policy can therefore improve the spacing metric while making the average passenger journey longer; the two endpoints need not move in the same direction.

The new forecast policy changes several components of dispatch together. The isolated successor intervention rarely changes the selected hold in the generated worlds, so the forecast bundle's mean difference gives little evidence about the timetable forecast itself. The held-out comparison also changes schedule spacing and jitter together. The algebra in [@prop:transit-successor-expectation] describes a focal hold at fixed counts. The full-world comparison is sensitive to arriving riders, queue competition, downstream censoring within the site and the discreteness of the hold menu. For the original forecasting comparison, the forecast-minus-ablation contrast was $+0.09$ passenger-seconds (paired SE 6.74), with identical accrued delay in all 64 regular worlds and differences in three held-out worlds; the earlier independent validation found a stress gain of 4.131 (SE 0.9909) while the original 128-pair stress estimate was 2.148 (1.526), illustrating how small the signal is relative to paired uncertainty. In contrast, the corridor penalty is large and consistent in sign across original development, independent validation and prospective stress settings.

## Transfer holding with uncertain successor service

A short hold can avoid missed transfers, but its value depends on when an alternative bus actually leaves and whether it still has seats. The simulated interchange repeats a receiving departure followed by a limited-capacity successor. Riders carried over from an earlier cycle board before newly arriving transfers. At each decision the dispatcher knows the through load, the size and readiness time of the incoming group, and the current queue, consistent with the bounded observation view formalized in [@def:dispatcher-information]. The successor departure is drawn from two possible gaps. A binary message imperfectly predicts which gap will realize. The realized gap enters the event ledger only after the holding choice.

$$
G(h,s)=n_c(s-h)-n_i h
$$ {#eq:m11f176ab9acc}

The no-spill accounting in [@eq:m11f176ab9acc] gives the gross delay saving from a hold of length $h$ for $n_c$ newly caught riders, $n_i$ riders already committed to departure, and a successor gap $s$. Capacity changes who boards at each departure and can leave riders for the next cycle. Both policies account for these queues with a common continuation estimate. The nominal arm uses a fixed successor gap, while the forecast arm updates the two-point gap distribution from the message and computes expected holding loss. The two arms can leave immediately or apply the same fixed hold.

Each comparison uses the same rider counts, readiness and successor draws. The development condition gives dispatch weak messages, and the mechanism condition raises their accuracy. Stress reduces the available seats and increases transfer loads, testing how persistent spill changes the response to successor timing. We score accrued passenger time and record the additional time required for terminal clearance. The simulator assumes accurate feeder readiness and omits downstream vehicle responses.

The original paired estimates in [@tbl:paired-transfer] span development, mechanism and stress settings. The comparator is nominal gap and the proposed rule is forecast gap. The score measures accrued passenger-seconds per interchange episode, with lower scores preferred; the difference subtracts the comparator from the proposed rule and the last column counts identical scores.

| Setting | Worlds | Comparator | Proposed | Difference | Paired SE | Ties |
|:---|---:|---:|---:|---:|---:|---:|
| Development | 64 | 9205 | 9200 | -5 | 3.507 | 62 |
| Mechanism | 128 | 1.278e+4 | 1.275e+4 | -22.73 | 7.813 | 102 |
| Stress | 128 | 5.687e+4 | 5.687e+4 | -2.148 | 1.526 | 126 |

: Original paired estimates for transfer holding with successor uncertainty. The difference is forecast minus nominal gap in passenger-seconds per interchange episode; ties count identical scores. {#tbl:paired-transfer}

The stress contrast is imprecise relative to its distance from zero. The proposed rule improves the score in 2 stress worlds and worsens it in 0, and stored decision records differ in 2 worlds. The recovery measure is defined as additional passenger-seconds needed to clear the terminal queue; its stress means are 2.355e+4 for the comparator and 2.355e+4 for the proposal. A shared transfer readiness is known, and successor vehicles follow exogenous service times.

The prospective transfer results confirm the same qualitative pattern with higher precision on the restoration contrast. With the labels held fixed, the stress gain was 4.336 (SE 1.164), mechanism 10.58 (SE 4.379) and restored 11.38 (SE 2.14); stress minus mechanism was −6.24 (SE 4.497), and restoration minus stress was +7.041 (SE 2.04), with no ties among changed action records. Restoring capacity on the following service raised the estimated gain of the forecast rule; most stress episodes tied, and the mean benefit depends on the small subset of passengers for whom a service change affects a later connection.

**Decision boundary.** With enough seats and no residual queue, a hold that catches a transfer group reduces passenger time exactly when the group's saved waiting time exceeds the delay imposed on through riders, as stated in [@prop:transit-caught-hold] and the Lean `Integrated.Transit.primary_hold` theorem. The exact grid shows the boundary is sharp: a 30-second hold with 19 incumbents and one caught transfer yields zero net saving at a 600-second successor and a 50 passenger-second loss at a 550-second successor.

## Headway regulation under dwell feedback

An uneven bus headway can become self-reinforcing as a late bus finds more waiting riders, boards for longer, and increases the separation ahead of it; the corridor dynamics in Methods implement that feedback with load-dependent dwell and fluid arrivals. The fluid waiting area in [@eq:m4b22549c2168] shows why a local equalization can reduce the two adjacent waiting triangles while repeated holds propagate lateness at corridor ends or impose onboard costs. We pair running-time disturbances across policies, compare low and moderate disturbance conditions, and stress the mechanism with both greater running-time variation and stronger dwell feedback. This design anticipates smaller internal gap errors under headway regulation while leaving the overall passenger-time benefit open.

The original paired estimates in [@tbl:paired-headway] compare timetable hold with headway hold across the three original settings. The score measures platform and holding passenger-seconds per corridor, with lower scores preferred; the difference subtracts the comparator from the proposed rule and the last column counts identical scores.

| Setting | Worlds | Comparator | Proposed | Difference | Paired SE | Ties |
|:---|---:|---:|---:|---:|---:|---:|
| Development | 64 | 3.226e+4 | 3.337e+4 | 1111 | 92.13 | 0 |
| Mechanism | 128 | 3.682e+4 | 3.797e+4 | 1150 | 192.2 | 0 |
| Stress | 128 | 1.235e+5 | 1.253e+5 | 1733 | 434.5 | 0 |

: Original paired estimates for headway regulation under dwell feedback. The difference is headway minus timetable hold in platform and holding passenger-seconds per corridor; ties count identical scores. {#tbl:paired-headway}

Under stress the mean favors the comparator. The proposed rule improves the score in 37 stress worlds and worsens it in 91. Stored decision records differ in 128 worlds. The recovery measure is defined as mean absolute deviation of internal departure gaps from the nominal headway; its stress means are 129.4 for the comparator and 45.4 for the proposal. One corridor with fluid arrivals, a reference departure and no overtaking omits network responses.

The independent validation and prospective protocol reinforce both halves of this conclusion. Validation stress gave a gain of −1603 (SE 227.5; 159 wins, 353 losses), and prospective stress gave −1618 (SE 225.1; 170 wins, 342 losses), with the recovery gap-error contrast at −82.94 (SE 1.303) in validation and −84.47 (SE 1.341) in the prospective protocol. Restoring demand to 0.06 left the passenger-time penalty at −1477 (SE 165.8) and the gap-error difference at −66.80 (SE 1.348). A closer match to regular gaps does not establish a reduction in total delay when onboard riders wait through a hold.

**Decision boundary.** For two adjacent platform intervals with fixed outer endpoints, shifting the middle departure later reduces total local cost only if the platform saving exceeds the onboard holding cost, as in the Lean `Integrated.Transit.second_shift` theorem and the obligation summary. Even perfect local spacing can increase total cost; `Integrated.Transit.second_even_but_worse` exhibits a ten-second hold that equalizes gaps but raises total cost.

## Paired uncertainty, Bayesian summaries and formal scope

In [@fig:paired], a positive value favors the proposed policy after orienting each outcome to its preferred direction. The panel shows original and independently generated paired estimates side by side. Intervals describe Monte Carlo uncertainty under each specified generator. Reusing a seed across settings need not preserve every draw when program branches change. The intervals do not address model misspecification, repeated comparisons or uncertainty about real population parameters. A tie in a finite simulation leaves open differences on other histories.

![Original and independently generated paired estimates for both studies. Squares show the original 128-pair estimates and circles the 512-pair independent-validation estimates; whiskers extend 1.96 paired standard errors either side of each mean. Positive values favor the proposed policy after orienting each outcome, and panels use separate scales and units.](figures/paired.png){#fig:paired width=100% fig-alt="Two-panel forest plot of original 128-pair and independent-validation 512-pair estimates. Study I transfer protection: original mechanism +22.7, validation +16.0, original stress +2.15, validation +4.13 passenger-seconds per interchange. Study II headway regulation: original mechanism −1,150, validation −1,422, original stress −1,733, validation −1,603 passenger-seconds per corridor. Positive favors the proposed rule."}

A score improvement counts as a win. We estimate the chance of a decisive pair and, conditional on a difference, the chance of a win. Both probabilities have independent symmetric beta priors with half-unit shapes. The summary in [@tbl:challenge] gives the posterior predictive probability of a win in a fresh simulation under each original setting. When every pair ties, the conditional win probability stays at its prior. For the magnitude comparison we orient each score difference $g$ so positive favors the proposal, keep the same seed label $i$ across the two settings, and calculate

$$
s_i=g_{i,\mathrm{stress}}-g_{i,\mathrm{mechanism}}.
$$ {#eq:md0883ca386be}

The paired shift in [@eq:md0883ca386be] describes how the oriented difference changes between settings. Shift is its mean in each study's own score units; SD is the posterior standard deviation of the mean under uniform simplex weights on the observed seed labels. It describes sensitivity to their relative weights and cannot capture outcomes absent from the simulations.

| Study | Mechanism | Stress | Shift | SD |
|:---|---:|---:|---:|---:|
| Transfer | 0.1864 | 0.01615 | −20.59 | 7.553 |
| Headways | 0.305 | 0.2896 | −582.6 | 465.9 |

: Posterior predictive probability of a win under the original mechanism and stress settings, with the paired shift and its posterior SD. Probabilities use independent symmetric beta priors with half-unit shape; shifts are in each study's own score units. {#tbl:challenge}

For the transfer rule, the posterior predictive stress win probability is 0.01615 and the shift is −20.59 (SD 7.553), consistent with fewer opportunities to save time under stress. For headways, the stress win probability is 0.2896 and the shift is −582.6 (SD 465.9): the policy can improve spacing and still impose additional passenger time. These outcomes require separate welfare weights. A passenger-level check should reconstruct denied boardings and the next usable departure instead of treating arrival at the platform as completed travel.

JAX computes the paired moments and predictive probabilities [@jaxteam], and RxInfer independently fits both probability factors [@bagaev2023]. Both use the same outcome records. Agreement checks the computations, while the simulation assumptions require separate validation. Changing the symmetric beta shape from one half to one changed the validation stress win probability only from 0.03317 to 0.03318 for Study I and from 0.3106 to 0.3107 for Study II; the prior sensitivity is tiny relative to the between-setting shift.

The Lean developments make the formal scope explicit. In `formal/Domain.lean`, `hold_benefit_iff` and `offset_from_gross_headway` establish the exact focal-hold threshold and the overstatement of the gross heuristic; `point_forecast_value`, `expected_caught_gain`, `shorter_successor_lowers_gain` and `nominal_gross_bias` justify the conditional statements in [@prop:transit-successor-expectation] and [@prop:nominal-gross-bias]. `formal/Paired.lean` and `formal/PairedRisk.lean` establish monotonicity, midpoint waiting decomposition, paired-shift invariance, offset cancellation, predictive simplex identities and prior behaviour when no decisive observations occur. `formal/Integrated.lean` supplies the conditional decision boundaries cited above. These proofs cover stated algebra, identities and implications on fixed arguments; matching executable checks test boundaries on constructed examples. Neither step establishes that the assumed data-generating process holds in the field.

## Ledger, recovery and penalty sensitivity

Recovery service makes the unresolved-journey assumption operational. A fixed fee per unfinished journey prices each stranded rider equally. A capacity-constrained continuation can charge additional headways on one route while the other queue clears immediately. The extension in [@def:recovery-delay] and [@prop:recovery-penalty] examines the waiting time that added departures would create and leaves the original dispatch behavior in place. If operators anticipated recovery service before dispatch, their connection-holding incentives could change. The recovered-delay comparison also omits downstream riding time, new post-cutoff arrivals and the operating cost of supplying the recovery fleet. The 64-world results establish sensitivity within the stated synthetic scenarios, not a universal ranking.

For this development fixture, total delay favors transfer-aware dispatch and journey resolution favors headway dispatch. The service-end treatment affects the comparison between those policies. Across the tested penalties for an open journey in [@tbl:penalty], headway dispatch and transfer-aware dispatch exchange rank; the break-even of $7408/9 = 823.1$ seconds per unresolved rider is a property of these ten worlds, and the omission analysis shows how much that boundary depends on which development worlds are included (dropping seed 9 gives 249.5 seconds; dropping seed 0 gives 3,391.3 seconds). On the 64-world extension, the accrued difference was −843.1 passenger-seconds per world (95% bootstrap interval −1,234.3 to −457.5), and the cohort decomposition was −648.9 for transfer riders, −225.5 for through riders and +31.3 for local riders, with 0.156 more unresolved riders under transfer-aware dispatch. With five-seat recovery fleets, the mean difference moved from −833.7 at zero offset to −646.2 at 1,200 seconds, and the 1,200-second intervals for both five-seat and twenty-seat fleets included zero; the twenty-seat fleet cleared every route queue in one departure, and five seats changed the immediate-recovery mean by 9.4 passenger-seconds relative to twenty seats via the floor term in [@eq:recovery-delay].

If actual service after closing can be observed, a follow-up could extend the ledger to the next available departures and measure extra waits for unresolved riders, then ask whether the mean ranking survives within matched worlds. A capacity-constrained recovery vehicle would need to appear in both policy ledgers. The paired design controls demand and vehicle variation within the simulator, but policy choices affect later queue lengths even with identical input realizations. Individual riders share buses and compete for seats, so a rider-level comparison alone would exaggerate the number of independent observations. The ten development worlds serve as a diagnostic for implementation and fixture behaviour; there is no uncertainty estimate for a target population, and no service data were used for calibration.

## Exploratory sensitivity of the comparisons

We chose the following diagnostics after examining the registered outcomes. All calculations reuse the public labels. The comparisons describe what happens inside the simulators and supply no independent replication. All parameters outside the two named controls remain at their registered stress values. Each cell reports the average paired gain and its standard error; positive gain favors the proposal (forecast gap in Study I; headway holding in Study II). The interaction is the change in gain from the first row to the last under the alternative assumption minus the same change under the original assumption, formed within each label before taking its mean and standard error. A small interaction can coexist with different gains throughout the grid. In a sequential simulation the same random stream can yield a different event sequence after the first parameter change.

### Changing two assumptions together

Write $g_i(a,b)$ for the oriented gain on label $i$. The registered parameter moves from the stressed value $a_0$ to the restored value $a_1$. We repeat that comparison after changing a second parameter from $b_0$ to $b_1$. For each label we calculate

$$
I_i = [g_i(a_1,b_1)-g_i(a_0,b_1)]-[g_i(a_1,b_0)-g_i(a_0,b_0)].
$$ {#eq:twofactors}

The interaction in [@eq:twofactors] has the units of gain. We average it over 512 labels and calculate the standard error from the paired interactions, with no correction for inspecting multiple cells.

#### Transfer time saved

Does greater successor capacity still help when the service forecast is unreliable? The proposal `forecast_gap` competes with `nominal_gap`; gain is measured in accrued passenger-seconds per interchange episode. The two gain columns in [@tbl:sensitivity-transfer] vary `message_accuracy`.

| Successor capacity | Original 0.85, gain (SE) | Alternate 0.55, gain (SE) |
| --- | --- | --- |
| 4 | 4.3359 (1.1642) | 2.8809 (1.3147) |
| 5 | 6.2988 (1.6087) | 1.3477 (1.9531) |
| 6 | 9.6387 (1.8613) | 6.6992 (1.6482) |
| 7 | 8.8965 (2.1256) | 3.0566 (2.1934) |
| 8 | 11.377 (2.1401) | 4.7949 (2.0795) |

: Exploratory two-factor sensitivity for Study I over 512 reused labels. Each cell reports the paired gain in passenger-seconds per interchange episode with its paired standard error; positive gain favors forecast over nominal dispatch. {#tbl:sensitivity-transfer}

The original endpoint change was 7.041 (2.0398). The alternative change was 1.9141 (2.0854). Their paired interaction was **-5.127 (1.6782)** in the same units. Holding the second parameter at its original value, moving successor capacity between endpoints changed the released observations for 0 labels, the pair of policy outputs for 333 and the pair of scores for 512; the gain changed for 57 labels, and the winning policy switched strictly for 0. A policy output can include a probability even when the terminal action stays the same.

The response to additional successor seats is uneven. At the original forecast accuracy all 512 labels change at least one score, but only 57 change the paired gain. Capacity can reduce both policies' waiting costs together. A weaker alert makes the endpoint improvement smaller.

#### Corridor time saved

Does lower demand favor holding when there are no initial through riders? The proposal `headway_hold` competes with `timetable_hold`; gain is measured in platform and holding passenger-seconds per corridor. The two gain columns in [@tbl:sensitivity-headway] vary `through`.

| Demand | Original 5, gain (SE) | Alternate 0, gain (SE) |
| --- | --- | --- |
| 0.105 | -1618.3 (225.1) | 3717.4 (208.81) |
| 0.09375 | -1523.1 (220.5) | 3314.6 (203.97) |
| 0.0825 | -1395.5 (213.51) | 2901.1 (196.15) |
| 0.07125 | -1356.9 (195.49) | 2377.6 (177.99) |
| 0.06 | -1477.4 (165.82) | 1724.5 (149.74) |

: Exploratory two-factor sensitivity for Study II over 512 reused labels. Each cell reports the paired gain in platform and holding passenger-seconds per corridor with its paired standard error; positive gain favors headway over timetable holding. {#tbl:sensitivity-headway}

The original endpoint change was 140.87 (168.6). The alternative change was -1993 (163.62). Their paired interaction was **-2133.8 (45.054)** in the same units. Holding the second parameter at its original value, moving demand between endpoints changed the released observations for 0 labels, the pair of policy outputs for 512 and the pair of scores for 512; the gain changed for 512 labels, and the winning policy switched strictly for 112. A policy output can include a probability even when the terminal action stays the same.

Removing initial through riders reverses the sign of the mean policy comparison at every tested demand. Waiting on the platform and time aboard enter the same passenger-second total. A field evaluation needs through-rider loads and arrival rates at the same stops to interpret the holding rule.

![Exploratory two-factor sensitivity grids on the 512 registered labels per study. Points are paired mean gains with one paired standard error; positive gain favors the proposal (forecast-gap in Study I, headway holding in Study II). In Study I the capacity benefit is smaller at weaker message accuracy (interaction −5.127, SE 1.678); in Study II lowering demand and removing initial through riders reverses the ranking (interaction −2,133.8, SE 45.054).](figures/sensitivity.png){#fig:sensitivity width=100% fig-alt="Two-panel line plot of exploratory gains by factor level. Study I panels plot gain versus successor capacity 4 to 8 for message accuracy 0.85 and 0.55; Study II plots gain versus demand 0.105 to 0.06 for through load 5 and 0. Both show one-standard-error bars, zero lines, interaction estimates (−5.127, SE 1.678; −2,133.8, SE 45.054) and n=512 labels."}

The two-panel plot in [@fig:sensitivity] displays the two grids with error bars and reference lines at zero. A line joins evaluated settings to guide the eye; it does not specify an interpolation law.

### What is recovery worth?

Let $g$ denote mean gain and $r$ the proposed policy's mean recovery loss minus the baseline's. A nonnegative weight $t$ converts recovery units into score units. For this hypothetical tradeoff,

$$
U(t)=g-tr,\qquad
(\forall t\geq 0,\ U(t)>0)\ \Longleftrightarrow\ (g>0\ \land\ r\leq 0).
$$ {#eq:recoverysign}

The equivalence in [@eq:recoverysign] follows by testing zero and allowing arbitrarily large weights. Recovery may already contribute to the primary score. The weight measures an additional preference and needs a separate justification before practical use. In the transfer study, mean terminal recovery ties in each setting, so adding a recovery charge leaves the proposal's lead unchanged. In the headway study, the proposed policy reduces gap error while increasing passenger time. It becomes preferable only above approximately 31.56, 19.16 and 22.12 passenger-seconds per second of gap error in the mechanism, stress and restored settings, respectively. Using these thresholds for a decision requires an explicit valuation of gap regularity.

### How concentrated is a strict lead?

Orient individual contributions $x_i$ toward the leading arm. For any threshold $z\geq 0$, removing a set $D$ of at most $k$ labels discards a total bounded by

$$
\sum_{i\in D} x_i\ \leq\ kz+\sum_i\max(0,x_i-z).
$$ {#eq:omitpairs}

Each term in [@eq:omitpairs] is at most its capped part plus the positive excess. Sorting contributions from largest to smallest attains the worst removal. We report the smallest prefix that can erase the lead while retaining at least one label in [@tbl:omissions]. A zero denotes an initial tie. If every pair favors one policy, no such prefix exists. The bound in [@eq:omitpairs] holds regardless of the probability that a particular pair goes missing.

| Setting | Study I omissions | Study II omissions |
|:---|---:|---:|
| Mechanism | 27 | 197 |
| Stress | 17 | 115 |
| Restored | 44 | 135 |

: Smallest targeted omission count that erases the mean lead while retaining at least one label in each prospective setting. A count of zero would denote an initial tie; every entry is positive. {#tbl:omissions}

The accompanying Lean development proves the conditional inequalities and checks recorded comparisons. The proofs do not establish field validity or the appropriateness of any recovery weight. The margins are small relative to the 512-label sample in Study I (17 labels under stress) whereas the corridor losses require 115 to 197 labels, reinforcing that the transfer mean is fragile while the corridor passenger-time penalty is broad.

## Limitations and threats to validity

**Construct validity.** The primary endpoints are synthetic passenger-seconds and derived score differences, not social welfare, operating cost or reliability as riders experience it. The delay reference counts queueing until boarding or closing and onboard hold time, censors riders still waiting at the horizon, and treats walking and onward riding as outside the delay measure. A fixed per-journey penalty prices each unresolved rider equally, while the recovery extension charges the extra wait of later vehicles but still omits downstream riding time, new post-cutoff arrivals and the operating cost of supplying recovery vehicles. Planned-connection misses follow the published timetable even when a rider gains an earlier bus, so delay improvements can appear with an unchanged missed count, as in the seed-17 replay ([@ex:seed17-hold]). Recovery-adjusted and unresolved counts measure different values. The optional sensing control scores nats under a binary prediction model and cannot be converted to passenger-seconds.

**Statistical validity.** Paired standard errors quantify Monte Carlo variation across the specified synthetic generators, not sampling uncertainty from a real population, route or service day. Finite samples have many ties, and a mean over decisive pairs can diverge from win counts; the transfer stress contrast is imprecise relative to its distance from zero and sensitive to which worlds are included (the development break-even moves from 249.5 to 3,391.3 seconds when one world is omitted). The three settings within a study reuse the same labels, so their errors are dependent, and the two studies use different labels and units. The Bayesian posterior predictive probabilities depend on the stated symmetric beta prior and on the same seed labels; changing the shape from one half to one moved validation stress probabilities only from 0.03317 to 0.03318 and from 0.3106 to 0.3107, but prior sensitivity and multiplicity across many summaries remain. Exploratory two-factor grids, margins and omission thresholds were chosen after examining registered outcomes, have no multiplicity correction, and are descriptive; a sequential simulation can change the event stream when a generator parameter changes, so matched labels do not guarantee identical paths across settings.

**Internal validity.** The stress comparison changes several parameters at once—capacity, loads, successor-gap probability, demand, dwell per rider and shock—so it does not isolate a single mechanism. Single-factor restorations change one stressed parameter at the stressed values of all others; their effect can differ at another point in the model, and a null restoration contrast does not establish equivalence. The forecast bundle changes readiness, count and accounting components together, and the isolated successor ablation rarely changes holds; the held-out comparison changes schedule spacing and jitter together. Holds do not propagate to upstream feeder arrivals, later trips or downstream stop users, and fixed departure-time boarding with a deterministic walking interval excludes variable door dwell, accessibility needs, standing capacity and walking-speed differences. The dispatcher observes one eligible message per feeder in a two-route layout, where the observed transfer count can approximate a destination-specific forecast because there is only one possible counterpart route; transfer volume in a larger network would require its own observation model and validation. Capped local holds constrain added delay to a minute per bus decision, but passenger waits can still stretch to headway scale and beyond. Extending the horizon or adding subsequent service could change the ranking by resolving currently censored journeys.

**External validity and simulator versus real system.** Both studies are controlled synthetic worlds with no service data used for calibration. Nominal ready-time errors are independent and symmetric, reported counts are clipped to feasible bounds, and the message-shift intervention imposes a common bias or total blackout rather than intermittent loss or traffic-dependent error. The early-versus-late asymmetry shows that the sign of timing errors matters, not only their absolute size, because an early forecast can make immediate departure appear sufficient while a late forecast can move the same group beyond the available hold window; either change can remove a hold, and a changed queue can affect later choices. The corridor uses constant fluid arrivals, fixed through load, no overtaking and a reference boundary departure; estimating dwell response from measured boardings and door times and reserving separate service days are prerequisites for field claims, and overtaking, denied boarding and skipped stops would invalidate the ordered fluid approximation. The transfer study assumes accurate feeder readiness and omits downstream vehicle responses. A live deployment claim would require forecast calibration, capacity-preserving randomized or matched comparisons, and evidence about downstream and accessibility effects. The ten development worlds are a diagnostic for implementation and fixture behaviour, not a population estimate, and independent validation checks implementation under shared model assumptions rather than empirical validity. Formal Lean results establish conditional algebraic statements; matching executable checks test boundaries on constructed examples; neither establishes field validity or the appropriateness of any welfare weight.

## Implications and next tests

1. **Field calibration with a frozen holdout.** Freeze routes and service days before scoring, with an explicit holdout by schedule regime. Record only messages actually released before the decision, published next-trip information and its revision time, realized boarding and departure clocks, independently reconstructed wait and recovery, and missing or unenrolled trips. Assess ETA and count calibration in development service. Compare candidate holds and a fixed baseline by prospective matched random assignment or by a replay with an independently validated transition and demand model. Use service days or disruption clusters as the pairing unit, retain runs with unresolved riders, and report cohort and tail outcomes with accrued and recovery-adjusted totals. A falsification test is whether the transfer gain survives when denied boardings, residual queues and next-departure recovery are observed directly; if it disappears, capacity and ledger placement rather than forecasting explain the apparent benefit.

2. **Separate forecast, capacity and incidence mechanisms.** A discriminating evaluation should replay time-stamped arrivals and boardings, perturb successor-message accuracy separately from successor capacity, and randomize feasible holding gains. The exploratory interaction was −5.127 (SE 1.678) for capacity with weaker message accuracy; a pre-registered replication that finds the opposite sign, or a capacity benefit that persists unchanged when forecasts are degraded, would challenge a forecast-mediated mechanism. For the corridor, estimate dwell response from measured boardings and door times on earlier route days, freeze parameters, and compare headway and timetable rules at matched holding budgets on held-out route days. Stratify by through load: the exploratory removal of initial through riders reversed the mean ranking at every tested demand, so a field test should test whether the passenger-time penalty persists on low-load vehicles. If the penalty disappears with lower through loads or retuned holding gains, onboard holding cost is the operative mechanism; if it persists on nearly empty vehicles, another explanation is required.

3. **Operationalize ledger boundaries and recovery.** Where actual service after closing can be observed, extend the ledger to the next available departures and measure extra waits for unresolved riders rather than assigning a single scalar penalty. Re-estimate whether the 823.1-second development break-even falls inside the observed range, and report platform waiting, onboard hold time and denied boarding separately by passenger cohort. Test whether a capacity-constrained recovery vehicle reverses the ranking at plausible fleet sizes; the 9.4 passenger-second immediate-recovery difference between five and twenty seats gives a concrete scale for that check.

4. **Pre-register multiplicity and decision rules.** Future analyses should pre-register the primary endpoint, multiplicity handling and any welfare or gap-regularity weight before inspecting labels. A prospective test should report paired uncertainty around delay, tail waits and unresolved counts and evaluate whether the forecast sign asymmetry appears in measured ETA error distributions. Vary demand and network topology across independent frozen seeds, compare policies under matched information and query budgets, and verify that no downstream or accessibility effect is omitted before any live-use claim. Successful replication would show stable sign and calibrated uncertainty across independent service days; failure would narrow the claims to the stated synthetic regimes.

## Conclusion

Across two linked paired synthetic studies, transfer protection guided by a noisy successor forecast produced a small positive mean passenger-time gain under stress (4.336 passenger-seconds per interchange, paired SE 1.164; 18 wins, 493 ties, 1 loss) that increased when successor capacity was restored, while headway regulation reduced departure-gap error yet increased total passenger time under stress (−1,618 passenger-seconds per corridor, SE 225.1; 170 wins, 342 losses) even after demand was restored. The two results share a common lesson: who bears the delay, which terminal service is included, and how unresolved journeys are valued can change both the size and the sign of a policy comparison. The evidence is conditional on controlled synthetic generators, finite paired samples and stated accounting rules; rigorous field calibration, passenger-group observation and pre-registered uncertainty reporting are the next tests.
