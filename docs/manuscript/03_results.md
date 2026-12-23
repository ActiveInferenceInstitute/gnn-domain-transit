# Results

This section leads with the registered 512-label prospective comparisons, then reports earlier development, held-out, independent-validation and exact-grid controls. Throughout, the transfer study measures passenger-seconds per interchange episode and the corridor study measures platform and holding passenger-seconds per corridor; lower values are better in both. For paired gains we orient each outcome so positive favors the proposed policy. Ties are retained in every denominator and are never counted as wins or losses.

## Primary prospective comparison

In the registered prospective protocol, the primary endpoint is the stress mean paired gain over 512 shared labels per study. Under stress, the transfer forecast rule saved an estimated 4.336 passenger-seconds per interchange (paired SE 1.164; $n = 512$) and won on 18 pairs, tied on 493 and lost on 1. Restoring successor capacity from 4 to 8 raised the paired gain relative to stress by 7.041 passenger-seconds (SE 2.040). In the corridor study, headway holding under stress changed passenger time by −1,618 passenger-seconds per corridor (SE 225.1; $n = 512$; 170 wins and 342 losses), indicating longer passenger journeys, even though its proposed-minus-comparator change in mean absolute internal departure-gap error was −84.47 seconds (SE 1.34). Restoring demand from 0.105 to 0.06 left the passenger-time penalty in place: the restoration-minus-stress contrast was +140.9 passenger-seconds (SE 168.6). The paired outcomes in [@tbl:prospective] cover all three settings; [@fig:evidence] displays the same paired gains with 95% confidence intervals.

| Study and setting | Gain (SE) | Wins | Ties | Losses | Changed |
|:--|--:|--:|--:|--:|--:|
| I · mechanism | 10.58 (4.379) | 84 | 410 | 18 | 102 |
| I · stress (primary) | 4.336 (1.164) | 18 | 493 | 1 | 19 |
| I · restored | 11.38 (2.14) | 54 | 452 | 6 | 60 |
| II · mechanism | −1325 (98.5) | 126 | 1 | 385 | 511 |
| II · stress (primary) | −1618 (225.1) | 170 | 0 | 342 | 512 |
| II · restored | −1477 (165.8) | 166 | 0 | 346 | 512 |

: Prospective paired outcomes over 512 shared labels per study. Study I measures accrued passenger-seconds per interchange episode (positive favors forecast over nominal dispatch); Study II measures platform and holding passenger-seconds per corridor (positive favors headway over timetable holding). "Changed" counts labels whose complete reference action records differ. {#tbl:prospective}

![Prospective paired gains with 95% confidence intervals (mean plus or minus 1.96 paired standard errors) across mechanism, stress and restored settings for Study I (transfer protection, passenger-seconds per interchange) and Study II (headway regulation, passenger-seconds per corridor), 512 shared labels per study. Positive gain favors the proposed policy; stress is the registered primary endpoint.](figures/evidence.png){#fig:evidence width=100% fig-alt="Two-panel forest plot of prospective paired gains with 95% intervals across 512 labels. Study I: stress 4.34 passenger-seconds per interchange, mechanism 10.58, restored 11.38. Study II: stress −1,618.3 passenger-seconds per corridor, mechanism −1,325.3, restored −1,477.4. Positive favors the proposed policy."}

The secondary contrasts sharpen the primary results. In Study I, the stress-minus-mechanism contrast was −6.240 passenger-seconds (SE 4.497); the recovery endpoint difference (proposal minus baseline) was exactly 0 (0) in all three settings because both policies cleared the same terminal queues under the frozen recovery rule. In Study II, the stress-minus-mechanism contrast was −293 (SE 201); the recovery endpoint (mean absolute deviation of internal departure gaps) differed by −84.47 (SE 1.341) under stress, −41.99 (SE 1.044) under mechanism and −66.80 (SE 1.348) under restored demand, always favoring headway holding on spacing while passenger time moved against it. Minus signs in the passenger-time score therefore reflect a real conflict between the regularity endpoint and the passenger-time endpoint, not a sign-coding artifact.

The registered primary and secondary endpoints are distinguished from exploratory and negative results as follows. The primary estimate is the stress mean paired gain in each study. Mechanism, restored, stress-minus-mechanism, restoration-minus-stress, recovery endpoint differences, wins, ties, losses and changed action records are secondary. Exploratory analyses include the two-factor grids, leave-one-out omission margins and alternative valuation thresholds reported in the Discussion; they were chosen after inspecting registered outcomes and reuse the same labels. Negative or null results include the rare separation of forecast and nominal-successor ablation in regular worlds, the absence of a sensing gain at base fees, and the zero-cost-increase cells at 600- and 650-second realized cadences in the exact grid.

## Transfer protection: earlier controls and mechanisms

### Held-out forecast comparison

The earlier generative forecast control compares accrued passenger-seconds under four arms on the same draws. The summary in [@tbl:generative] gives the development regular-service worlds (64) and the shorter-cadence, higher-jitter held-out worlds (128). Delay is measured in passenger-seconds per world. Differences are forecast minus nominal from paired worlds. Accrued delay differed in nine regular and sixteen held-out worlds. The forecast and the nominal-successor ablation had identical accrued delays in all regular worlds. They differed in three held-out worlds, and the forecast-minus-ablation contrast was $+0.09$ passenger-seconds (paired SE 6.74). In the held-out worlds the candidate's mean unresolved count was 14.72 versus 14.78 under the nominal rule, while the mean of the within-world 95th-percentile waits was 1,002.59 versus 999.45 seconds. The mean and the tail point in different directions.

| Service | Worlds | Nominal | Forecast | Gap (SE) | Adj. N | Adj. F |
|:--|--:|--:|--:|--:|--:|--:|
| Regular | 64 | 27,838.86 | 27,771.61 | −67.25 (39.94) | 37,284.17 | 37,198.17 |
| Shorter and more variable | 128 | 30,151.73 | 30,116.01 | −35.72 (42.89) | 40,820.48 | 40,780.07 |

: Generative forecast comparison across matched worlds. Columns give nominal-hold and forecast-hold mean accrued delay, the paired forecast-minus-nominal gap with its paired SE, and recovery-adjusted means for nominal (Adj. N) and forecast (Adj. F) arms, all in passenger-seconds per world. {#tbl:generative}

In the single-connection control with one transfer, 19 incumbents, a 30-second hold and a 550-second successor, a transfer ready at the door yields $520-570=-50$ passenger-seconds of gain. A transfer ready one second later yields $-570$. The recovery expression in [@eq:recovery-delay] adds 3,600 passenger-seconds for queues of seven and one under the stated five-seat service with a 300-second first departure, accounting for the initial offset for all eight riders and one additional headway for each of two riders in the longer queue.

### Earlier ten-world pilot

All 30 policy runs across the ten development worlds were independently scored. Each policy saw 1,352 rider records in total. Transfer-aware dispatch averaged 32.6 fewer passenger-minutes of delay per world than timetable dispatch and 12.3 fewer than headway dispatch. Against timetable dispatch the transfer-aware rule reduced total delay in eight worlds and tied in two. Against headway dispatch it reduced delay in seven worlds, tied in one and increased delay in two. The headway comparison ranged from a saving of 69.4 passenger-minutes to an increase of 46.1 passenger-minutes in a single world. The development summary in [@tbl:pilot] and the frontmatter plates [@fig:panel1] through [@fig:panel4] report the four headline outcomes of this control.

| Policy | Delay (p-min) | Missed | Open | P95 (s) | Through (p-s) |
|:-------|--------------:|-------:|-----:|--------:|--------------:|
| Timetable | 511.0 | 11.2 | 15.7 | 837.2 | 591 |
| Headway | 490.8 | 10.0 | 13.6 | 833.8 | 993 |
| Transfer-aware | 478.4 | 10.5 | 14.5 | 832.3 | 762 |

: Arithmetic means over ten matched development worlds. Delay measures wait accrued by closing plus onboard holds. Missed counts missed planned connections, Open counts unresolved riders, P95 averages the within-world delay percentile, and Through reports the onboard component of delay. {#tbl:pilot}

Relative to timetable, 38 riders across the ten worlds waited less and 127 waited longer under transfer-aware dispatch. The savings were concentrated among riders who avoided a later departure. Relative to headway dispatch, 277 waited less and 112 waited longer. Headway dispatch used a positive hold 3.2 times per six-bus world on average, compared with 2.8 for the transfer-aware rule and 2.0 for timetable dispatch. Headway dispatch had the fewest missed connections and unresolved riders, whereas transfer-aware dispatch incurred fewer through-rider hold seconds than headway dispatch. The frontmatter plates show passenger-time cost ([@fig:panel1]), missed planned connections ([@fig:panel2]), the within-world tail ([@fig:panel3]) and unresolved counts ([@fig:panel4]). Together they show why a single summary cannot settle the comparison: the tail waits differ only slightly across policies, and headway dispatch leaves fewer unresolved riders even though it records more onboard hold time.

### Separate replay at seed 17

At second 1532, bus A-1 arrived with eight riders continuing on board and seven riders already ready to board. A feeder estimate for B-1, generated at second 1440 and released at second 1485, predicted that five connecting riders would be ready by second 1583. Timetable dispatch left immediately. The transfer-aware rule chose a 60-second hold. Three B-1 riders became ready at second 1574 and boarded A-1 at second 1592. Under timetable dispatch those three boarded A-2 at second 2117. Each saved 525 seconds while eight through riders and seven local riders waited another 60 seconds each. [@ex:seed17-hold] works through the incidence arithmetic: beyond the net saving and unchanged counts, the three riders moved earlier than their planned A-2 connection, so the improvement appears in delay while the missed count stays fixed.

::: {.example #ex:seed17-hold title="Who bears the cost of a 60-second hold at seed 17"}
At the seed-17 replay, the transfer-aware rule holds bus A-1 for 60 seconds. Three connecting riders, ready at second 1574, board at second 1592 instead of taking A-2 at second 2117, saving $3\times525$ passenger-seconds. Eight through riders and seven local riders wait 60 seconds longer each, costing $15\times60=900$ passenger-seconds. The net saving is $3\times525-15\times60=675$ passenger-seconds, reducing total delay from 30,904 to 30,229; missed connections (8) and unresolved journeys (16) are unchanged. This worked trace illustrates the incidence accounting used in the development pilot, not a separate estimate of the prospective mean.
:::

### Stress test of forecast timing

The timing comparison in [@tbl:timing] reports the common-shift intervention on the message stream. Changed holds and worlds with additional delay count differences from nominal transfer-aware dispatch. Delay and open riders are means per world. Forecasts shifted earlier by half a minute led to more than twice as many changed holds as forecasts shifted later by the same amount (15 versus 7). Only the earlier half-minute shift and complete message loss exceeded headway delay; the headway mean in the development table is 490.8 passenger-minutes. The no-message replay recovered timetable delay and unresolved counts in every world.

| Forecast change | Changed holds | Delay (p-min) | Open riders | Slower worlds |
|:---|---:|---:|---:|---:|
| 30 s earlier | 15 | 501.5 | 15.4 | 6 |
| 15 s earlier | 8 | 483.8 | 14.6 | 2 |
| Unchanged | 0 | 478.4 | 14.5 | 0 |
| 15 s later | 6 | 480.3 | 14.2 | 3 |
| 30 s later | 7 | 485.2 | 14.2 | 4 |
| No messages | 10 | 511.0 | 15.7 | 8 |

: Controlled shift of feeder ready-time estimates across ten matched development worlds. Each row averages world delay in passenger-minutes and unresolved riders; changed holds count differences from nominal transfer-aware dispatch. {#tbl:timing}

### Penalty for an unresolved journey

The penalty sweep in [@tbl:penalty] re-scores the ten fixed development worlds as the unresolved-journey penalty increases. The first column assigns extra seconds to each open journey, the second reports mean score difference in passenger-seconds, and the remaining columns count wins under transfer protection, wins under headway control and ties. Score differences are transfer-aware minus headway. At a 900-second penalty, transfer-aware dispatch still wins seven worlds and headway dispatch has the lower mean. The break-even is exactly $7408/9 = 823.1$ seconds per unresolved rider. Dropping seed 9 moves it down to 249.5 seconds and dropping seed 0 moves it up to 3,391.3 seconds. Seed 9 contributes 4,164 passenger-seconds of savings and four fewer unresolved riders to the transfer-aware total. Seed 0 contributes 2,766 additional passenger-seconds and six more unresolved riders for that policy.

| Extra time | Mean gap | Transfer | Headway | Ties |
|--:|--:|--:|--:|--:|
| 0 | −740.8 | 7 | 2 | 1 |
| 600 | −200.8 | 7 | 2 | 1 |
| 900 | 69.2 | 7 | 2 | 1 |
| 1,200 | 339.2 | 5 | 4 | 1 |

: Sensitivity of the transfer-aware minus headway score to the penalty per unresolved journey over ten development worlds. Negative mean differences favor transfer-aware dispatch. {#tbl:penalty}

![Mean transfer-aware minus headway score difference in passenger-seconds per world at four unresolved-journey penalties (0, 600, 900 and 1,200 seconds), across 10 matched development worlds. Whiskers show one paired standard error, the dashed line marks the 823.1-second break-even, and negative values favor transfer-aware dispatch.](figures/panel-5.png){#fig:panel5 width=94% fig-alt="Point-and-line chart of mean transfer-aware minus headway score difference in passenger-seconds per world at 0, 600, 900 and 1,200 second unresolved penalties; values −740.8, −200.8, 69.2, 339.2 with paired standard errors and break-even 823.1 seconds; negative favors transfer-aware."}

## Passenger costs with continued boarding after the cutoff

On 64 matched extension worlds, transfer-aware minus headway accrued interchange delay averaged −843.1 passenger-seconds per world, with a 95% paired bootstrap interval of −1,234.3 to −457.5. The decomposition was −648.9 passenger-seconds for transfer riders, −225.5 for through riders and +31.3 for local riders. The through-rider saving compares two active holding rules across the full sequence of bus departures. Unresolved counts averaged 0.156 more riders under transfer-aware dispatch.

For five-seat buses, [@tbl:recovery] varies the first departure after cutoff. Each row reports the paired mean difference in passenger-seconds, its paired bootstrap interval and the number of worlds favoring transfer-aware service. The recovery contrast in [@fig:panel6] shows both five-seat and twenty-seat fleets.

| Offset (s) | Mean difference | 95% bootstrap interval | Wins |
|---:|---:|:---|---:|
| 0 | −833.7 | $[-1450.7,\,-295.2]$ | 41 / 64 |
| 300 | −786.9 | $[-1459.1,\,-178]$ | 37 / 64 |
| 600 | −740.0 | $[-1490.4,\,-43.2]$ | 35 / 64 |
| 1,200 | −646.2 | $[-1573.9,\,+229.8]$ | 34 / 64 |

: Recovery-adjusted transfer-aware minus headway differences in passenger-seconds per world for five-seat recovery fleets across 64 matched worlds. Negative differences favor transfer-aware dispatch; wins are worlds with a negative paired difference. {#tbl:recovery}

The twenty-seat recovery fleet clears each route queue in one departure in this sample, with mean differences of −843.1, −796.2, −749.4 and −655.6 passenger-seconds at offsets 0, 300, 600 and 1,200 seconds. With five seats and immediate recovery, the paired mean changes by 9.4 passenger-seconds relative to twenty seats. The floor term in [@eq:recovery-delay], summarized in [@prop:recovery-penalty], accounts for the difference: five seats force additional recovery departures on longer queues. Later first departures make the mean advantage smaller, and the intervals for both capacities include zero at the 1,200-second offset. The mean remains below zero for all tested combinations on these 64 worlds. The ten-world penalty reversal reported earlier concerns a different seed set. World records and recovery summaries (`evidence/extension.json`) retain both comparisons' cohort inputs and policy-specific terminal counts for the extension.

![Mean transfer-aware minus headway difference in recovery-adjusted passenger-seconds per world across 64 matched worlds for five-seat (filled markers) and twenty-seat (open markers) recovery fleets every 600 seconds, at first departure offsets of 0, 300, 600 and 1,200 seconds. Whiskers are 95% paired bootstrap intervals; negative values favor transfer-aware dispatch.](figures/panel-6.png){#fig:panel6 width=94% fig-alt="Recovery-adjusted paired difference plot across 64 matched worlds. Five-seat means −833.73 at +0 s, −786.86 at +300 s, −739.98 at +600 s, −646.23 at +1200 s with 95% bootstrap intervals; twenty-seat means −843.1, −796.2, −749.4, −655.6. Negative favors transfer-aware."}

## Independent validation of the original paired studies

The interchange gain was concentrated in a few episodes. Headway regulation increased total passenger cost in this corridor despite its local spacing objective. In [@tbl:validation], Study I measures passenger-seconds per interchange and Study II measures passenger-seconds per corridor. A positive gain favors the proposed policy. Each row has 512 paired comparisons and SE denotes the Monte Carlo standard error.

| Study and setting | Gain | SE | Wins | Ties | Losses |
|:---|---:|---:|---:|---:|---:|
| I · mechanism | 15.99 | 3.849 | 89 | 411 | 12 |
| I · stress | 4.131 | 0.9909 | 17 | 495 | 0 |
| II · mechanism | -1422 | 96.59 | 130 | 0 | 382 |
| II · stress | -1603 | 227.5 | 159 | 0 | 353 |

: Independent validation of the original paired studies over 512 fresh labels per study and setting. Positive gain favors the proposed policy in each study's own unit. {#tbl:validation}

### Study I validation

Holding limits can be derived from arrival and passenger estimates and their uncertainty [@daganzo2016]. We restrict the dispatcher to two hold durations and represent the successor gap with two possible values. Tracking riders who miss both departures makes the persistence of unserved demand measurable under this restricted policy.

The independent simulator assigns separate random streams to the successor gap, message error, transfer time, group size and through load. To evaluate waiting time, a second implementation records one absolute arrival timestamp for each transferring rider. It boards the oldest eligible riders at each departure. At the episode boundary, the number admitted must equal the number boarded plus the number still waiting. Through riders incur the holding time on their vehicle.

This ledger gives two complementary accounts. Accrued cost counts transfer waiting only to the episode boundary. The extended account adds the cost of emptying the remaining queue, using the nominal first departure and the prescribed spacing between subsequent departures. Development draws cross message accuracy with successor capacity. A difference between the two accounts would indicate that some apparent gains consist of moving waits beyond the scoring horizon.

Stress changed the mean gain by -11.86 (paired SE 3.977). The complete policy outputs differed in 101 mechanism worlds and 17 stress worlds. The recovery endpoint was additional passenger-seconds needed to clear the terminal queue. Its proposed-minus-comparator contrast was 0 under the mechanism and 0 under stress. Changing the symmetric beta shape from one half to one changed the predicted probability of a stress win from 0.03317 to 0.03318.

### Study II validation

Real-time headway information at control points can reduce the schedule slack needed to limit variation in spacing [@daganzo2009headway]. In our corridor, a smaller gap error may require additional waiting for through passengers. Reporting platform and onboard costs separately reveals whether the gain in regularity justifies those holds under the stated demand law.

The independent generator draws an entire trip for each vehicle before grouping its running times by stop. The second evaluator follows each vehicle from origin to destination and records its departures alongside those of its predecessor. This route through the calculation preserves the two constraints on dwell start, completion of the preceding segment and clearance by the bus ahead. Boarding demand is determined at that instant.

For a constant arrival rate, each interval between departures contributes the expected number of arrivals multiplied by half the interval length. The platform ledger ends at a common stop-specific horizon, with the final interval clipped there. The through-passenger ledger counts the full hold even for departures beyond that horizon. Development comparisons separate those two charges and headway error across three dwell sensitivities and two running-time disturbance levels. Removing both feedback and disturbance gives a check on the schedule.

Stress changed the mean gain by -180.4 (paired SE 200.7). The complete policy outputs differed in 512 mechanism worlds and 512 stress worlds. The recovery endpoint was mean absolute deviation of internal departure gaps from the nominal headway. Its proposed-minus-comparator contrast was -42.33 under the mechanism and -82.94 under stress. Changing the symmetric beta shape from one half to one changed the predicted probability of a stress win from 0.3106 to 0.3107.

## Exact perfect-forecast grid

Dispatch selects a positive hold in 264 of 504 cells at each realized successor interval. At 550 seconds, 20 selected holds add passenger time and the largest excess over the best fixed hold is 100 passenger-seconds. At 600 seconds no selected hold adds time, and 15 holds tie with immediate departure. At 650 seconds all positive selected holds save time. The selected holds repeat across the three realized successor intervals because the public information available to dispatch is identical in each.

With 19 through riders and one transfer just ready at 30 seconds, dispatch estimates a saving of 30 passenger-seconds. The realized saving is minus 50, zero or plus 50 passenger-seconds as the successor time changes from 550 to 600 to 650 seconds. Moving the transfer's readiness one second past the 30-second door boundary makes a fixed 30-second hold cost 570 passenger-seconds with no transfer benefit. These cases show both terms in [@prop:transit-caught-hold] and the 80 passenger-second overstatement identified in [@prop:nominal-gross-bias].

## Optional sensing control

At the base fees the best fixed schedule scored 0.411069 nats and the conditional rule scored 0.411069 nats. No grid point gave a measurable reduction from conditioning the last purchase on the first outcome. These scores concern prediction of the binary state under the specified channels. They cannot be converted to the domain outcome, so this control is reported as a separate null result and not as evidence about holding performance.

## What the evidence supports—and what it does not

**What the evidence supports.** Within the stated synthetic generators, message-updated successor forecasting yields a small positive mean passenger-time gain for transfer protection under stress (4.336 passenger-seconds per interchange, SE 1.164; 512 pairs), concentrated in 18 winning pairs with 493 ties and one loss. Restoring successor capacity increases that mean gain (7.041, SE 2.040). Headway holding changes the internal gap-deviation endpoint by −84.47 seconds under stress (SE 1.34) but changes total platform and onboard passenger time by −1,618 passenger-seconds per corridor (SE 225.1); restoring demand does not remove that penalty. The choice of unresolved-journey penalty and terminal-recovery service changes the magnitude and even the sign of the development-world comparison, and the nominal gross-headway heuristic is algebraically biased when the realized successor differs from the nominal cadence or when a hold reduces the saving credited to caught riders. The exact grid confirms that the sign of the realized saving depends on the realized successor interval and the 30- and 60-second boarding boundaries, and the message-shift control shows asymmetric degradation for early versus late forecasts.

**What the evidence does not support.** The results do not estimate an effect for a real transit population, service day or corridor. Paired standard errors quantify Monte Carlo variation across simulated worlds under the stated generator, not sampling uncertainty from field operations or model misspecification. The stress comparison changes several factors together, so it does not isolate the effect of forecast accuracy, capacity or demand by itself; single-factor restorations and exploratory two-factor analyses describe conditional sensitivity at tested points rather than a causal decomposition. Null contrasts—including the regular-world forecast-versus-ablation difference, the sensing control at base fees and the 600-/650-second zero-cost cells—do not establish equivalence, because a finite paired sample and a discrete hold menu can leave real differences unobserved. Tied scores are common and mean comparisons can disagree with win counts, so neither alone identifies a preferred policy for a real operator. Coverage excludes passengers not generated inside the scored horizon, post-cutoff arrivals, downstream vehicle responses, operating costs and welfare weights beyond the stated passenger-second score.
