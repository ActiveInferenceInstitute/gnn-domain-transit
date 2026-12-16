# Results

## Successor-aware dispatch on matched worlds

The first pair of columns after the sample size gives accrued delay under the nominal and forecast rules. The difference is paired, with its standard error in parentheses. The last two columns apply the recovery adjustment to the same rules.

| Service | Worlds | Nominal | Forecast | Gap (SE) | Adj. N | Adj. F |
|---|---:|---:|---:|---:|---:|---:|
| Regular | 64 | 27,838.86 | 27,771.61 | −67.25 (39.94) | 37,284.17 | 37,198.17 |
| Shorter and more variable | 128 | 30,151.73 | 30,116.01 | −35.72 (42.89) | 40,820.48 | 40,780.07 |

Delay is measured in passenger-seconds per world. Differences are forecast minus nominal from paired worlds. Accrued delay differed in nine regular and sixteen held-out worlds. The forecast and the nominal-successor ablation had identical accrued delays in all regular worlds. They differed in three held-out worlds and the forecast-minus-ablation contrast was $+0.09$ passenger-seconds (paired SE 6.74). In the held-out worlds the candidate's mean unresolved count was 14.72 versus 14.78 under the nominal rule, while the mean of the within-world 95th-percentile waits was 1,002.59 versus 999.45 seconds. The mean and the tail point in different directions.

In the single-connection control with one transfer, 19 incumbents, a 30-second hold and a 550-second successor, a transfer ready at the door yields $520-570=-50$ passenger-seconds of gain. A transfer ready one second later yields $-570$. The recovery equation adds 3,600 passenger-seconds for queues of seven and one under the stated five-seat service, accounting for one additional headway for each of two riders in the longer queue.

## Earlier matched experiments

All 30 policy runs across the ten development worlds were independently scored. Each policy saw 1,352 rider records in total. Transfer-aware dispatch averaged 32.6 fewer passenger-minutes of delay per world than timetable dispatch and 12.3 fewer than headway dispatch. Against timetable dispatch the transfer-aware rule reduced total delay in eight worlds and tied in two. Against headway dispatch it reduced delay in seven worlds, tied in one and increased delay in two. The headway comparison ranged from a saving of 69.4 passenger-minutes to an increase of 46.1 passenger-minutes in a single world.

| Policy | Delay (p-min) | Missed | Open | P95 (s) | Through (p-s) |
|:-------|--------------:|-------:|-----:|--------:|--------------:|
| Timetable | 511.0 | 11.2 | 15.7 | 837.2 | 591 |
| Headway | 490.8 | 10.0 | 13.6 | 833.8 | 993 |
| Transfer-aware | 478.4 | 10.5 | 14.5 | 832.3 | 762 |

Table: Arithmetic means over ten matched worlds. Delay measures wait accrued by closing plus onboard holds. Missed counts missed planned connections, Open counts unresolved riders, P95 averages the within-world delay percentile, and Through reports the onboard component of delay.

Relative to timetable, 38 riders across the ten worlds waited less and 127 waited longer under transfer-aware dispatch. The savings were concentrated among riders who avoided a later departure. Relative to headway dispatch, 277 waited less and 112 waited longer. Headway dispatch used a positive hold 3.2 times per six-bus world on average, compared with 2.8 for the transfer-aware rule and 2.0 for timetable dispatch. Headway dispatch had the fewest missed connections and unresolved riders, whereas transfer-aware dispatch incurred fewer through-rider hold seconds than headway dispatch.

## Penalty for an unresolved journey

The first column assigns extra seconds to each open journey. The second reports mean score difference in passenger-seconds. The remaining columns count wins under transfer protection, wins under headway control and ties.

| Extra time | Mean gap | Transfer | Headway | Ties |
|--:|--:|--:|--:|--:|
| 0 | $-740.8$ | 7 | 2 | 1 |
| 600 | $-200.8$ | 7 | 2 | 1 |
| 900 | $69.2$ | 7 | 2 | 1 |
| 1,200 | $339.2$ | 5 | 4 | 1 |

Score differences are transfer-aware minus headway. At a 900-second penalty, transfer-aware dispatch still wins seven worlds and headway dispatch has the lower mean. The break-even is exactly $7408/9$ seconds per unresolved rider. Dropping seed 9 moves it down to 249.5 seconds and dropping seed 0 moves it up to 3,391.3 seconds. Seed 9 contributes 4,164 passenger-seconds of savings and four fewer unresolved riders to the transfer-aware total. Seed 0 contributes 2,766 additional passenger-seconds and six more unresolved riders for that policy.

## Separate replay at seed 17

At second 1532, bus A-1 arrived with eight riders continuing on board and seven riders already ready to board. A feeder estimate for B-1, generated at second 1440 and released at second 1485, predicted that five connecting riders would be ready by second 1583. Timetable dispatch left immediately. The transfer-aware rule chose a 60-second hold. Three B-1 riders became ready at second 1574 and boarded A-1 at second 1592. Under timetable dispatch those three boarded A-2 at second 2117. Each saved 525 seconds. Eight through riders and seven local riders waited another 60 seconds each. The net saving was $3\times525-15\times60=675$ passenger-seconds, reducing total delay from 30,904 to 30,229 passenger-seconds. Both rules still counted eight missed connections and 16 unresolved journeys. The three riders moved earlier than their planned A-2 connection, so the improvement appears in delay while the missed count stays fixed.

## Stress test of forecast timing

| Forecast change | Changed holds | Delay (p-min) | Open riders | Slower worlds |
|:---|---:|---:|---:|---:|
| 30 s earlier | 15 | 501.5 | 15.4 | 6 |
| 15 s earlier | 8 | 483.8 | 14.6 | 2 |
| Unchanged | 0 | 478.4 | 14.5 | 0 |
| 15 s later | 6 | 480.3 | 14.2 | 3 |
| 30 s later | 7 | 485.2 | 14.2 | 4 |
| No messages | 10 | 511.0 | 15.7 | 8 |

Changed holds and worlds with additional delay count differences from nominal transfer-aware dispatch. Delay and open riders are means per world. Forecasts shifted earlier by half a minute led to more than twice as many changed holds as forecasts shifted later by the same amount. Only the earlier half-minute shift and complete message loss exceeded headway delay. The no-message replay recovered timetable delay and unresolved counts in every world.



## Optional sensing control

At the base fees the best fixed schedule scored 0.411069 nats and the conditional rule scored 0.411069 nats. No grid point gave a measurable reduction from conditioning the last purchase on the first outcome. These scores concern prediction of the binary state under the specified channels. They cannot be converted to the domain outcome.

![Negative differences favor transfer-aware dispatch and positive differences favor headway dispatch.](figures/panel-5.png){#fig:panel5 width=94% fig-alt="mean delta passenger-seconds. 0 s penalty −740.8, 600 s penalty −200.8, 900 s penalty 69.2, 1200 s penalty 339.2."}

## Passenger costs with continued boarding after the cutoff

On 64 new worlds, transfer-aware minus headway accrued interchange delay averaged −843.1 passenger-seconds per world, with a 95% paired bootstrap interval of −1,234.3 to −457.5. The decomposition was −648.9 passenger-seconds for transfer riders, −225.5 for through riders and +31.3 for local riders. The through-rider saving compares two active holding rules across the full sequence of bus departures. Unresolved counts averaged 0.156 more riders under transfer-aware dispatch.

For five-seat buses, we vary the first departure after cutoff. Each row reports the paired mean difference in passenger-seconds, its paired bootstrap interval and the number of worlds favoring transfer-aware service.

| Offset (s) | Mean difference | 95% bootstrap interval | Wins |
|---:|---:|:---|---:|
| 0 | −833.7 | $[-1450.7,\,-295.2]$ | 41 / 64 |
| 300 | −786.9 | $[-1459.1,\,-178]$ | 37 / 64 |
| 600 | −740.0 | $[-1490.4,\,-43.2]$ | 35 / 64 |
| 1,200 | −646.2 | $[-1573.9,\,+229.8]$ | 34 / 64 |

The twenty-seat recovery fleet clears each route queue in one departure in this sample. With five seats and immediate recovery, the paired mean changes by 9.4 passenger-seconds relative to twenty seats. Additional departures explain the difference by [@eq:recovery-delay] and [@prop:recovery-penalty]. Later first departures make the mean advantage smaller, and the intervals for both capacities include zero at the 1,200-second offset. The mean remains below zero for all tested combinations on these 64 worlds. The ten-world penalty reversal reported earlier concerns a different seed set. World records and recovery summaries (`evidence/extension.json`) retain both comparisons' cohort inputs and policy-specific terminal counts for the extension.

![Transfer-aware minus headway, including terminal recovery. Labels show first departure offset. Each route has five seats every 600 seconds.](figures/panel-6.png){#fig:panel6 width=94% fig-alt="mean difference in passenger-seconds. +0 s −833.73, +300 s −786.86, +600 s −739.98, +1200 s −646.23."}

## Perfect forecasts and realized successor times

Dispatch selects a positive hold in 264 of 504 cells at each realized successor interval. At 550 seconds, 20 selected holds add passenger time and the largest excess over the best fixed hold is 100 passenger-seconds. At 600 seconds no selected hold adds time, and 15 holds tie with immediate departure. At 650 seconds all positive selected holds save time. The repeated choices across successor intervals reflect the identical public information in the three arms.

With 19 through riders and one transfer just ready at 30 seconds, dispatch estimates a saving of 30 passenger-seconds. The realized saving is minus 50, zero or plus 50 passenger-seconds as the successor time changes from 550 to 600 to 650 seconds. Moving the transfer's readiness one second past the 30-second door boundary makes a fixed 30-second hold cost 570 passenger-seconds with no transfer benefit. These cases show both terms in [@prop:transit-caught-hold].
