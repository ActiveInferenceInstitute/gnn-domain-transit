# Exploratory sensitivity to a second assumption

This exercise reuses the 512 recorded labels for each study. We chose the alternative settings after the original analyses. These comparisons give no new independent replication or empirical validation. All parameters outside the two named controls remain at their registered stress values. Each row reports the average paired gain and its standard error. Positive gain favors the proposal. The interaction is the change in gain from the first row to the last under the alternative assumption minus the same change under the original assumption. We form both differences within each label before taking their mean and standard error.

Run from a trusted domain checkout with Python 3.14 or 3.15. Each command replays both contexts, compares the two original endpoint ledgers exactly and checks the complete exploratory output.

```sh
python3.15 -I -B exploratory/sensitivity.py . primary --check exploratory/primary.json
python3.15 -I -B exploratory/sensitivity.py . second --check exploratory/second.json
python3.15 -I -B exploratory/test_sensitivity.py
```

The diagnostic counts exact changes in generated state, released observation, the pair of complete policy outputs, the pair of scores and the oriented gain. A policy output may include probabilities, timing or an internal record alongside a physical decision. A matched label reuses the random stream, while a changed generator parameter can change which events consume it. The two contexts share labels, so subtracting marginal standard errors is invalid. The tables are descriptive. We made no correction for inspecting multiple cells.

## Study I

Does greater successor capacity still help when the service forecast is unreliable?

The proposal `forecast_gap` competes with `nominal_gap`. Gain is measured in accrued passenger-seconds per interchange episode. The two columns vary `message_accuracy`.

| `successor_capacity` | Original 0.85, gain (SE) | Alternative 0.55, gain (SE) |
| --- | --- | --- |
| 4 | 4.3359 (1.1642) | 2.8809 (1.3147) |
| 5 | 6.2988 (1.6087) | 1.3477 (1.9531) |
| 6 | 9.6387 (1.8613) | 6.6992 (1.6482) |
| 7 | 8.8965 (2.1256) | 3.0566 (2.1934) |
| 8 | 11.377 (2.1401) | 4.7949 (2.0795) |

The original endpoint change was 7.041 (2.0398). The alternative change was 1.9141 (2.0854). Their paired interaction was **-5.127 (1.6782)** in the same units.

| Original context, first versus last row | Generated state | Observation | Policy output | Score | Gain | Strict preference reversal |
| --- | --- | --- | --- | --- | --- | --- |
| Labels changed out of 512 | 0 | 0 | 333 | 512 | 57 | 0 |

The response to additional successor seats is uneven. At the original forecast accuracy all 512 labels change at least one score, but only 57 change the paired gain. Capacity can reduce both policies’ waiting costs together. A weaker alert makes the endpoint improvement smaller.

[Machine-readable grid](primary.json) · [Original protocol](../studies/primary/protocol.json) · [Source model](../studies/primary/operators.py) · [Independent generator and scoring](../studies/primary/validation.py)

## Study II

Does lower demand favor holding when there are no initial through riders?

The proposal `headway_hold` competes with `timetable_hold`. Gain is measured in platform and holding passenger-seconds per corridor. The two columns vary `through`.

| `demand` | Original 5, gain (SE) | Alternative 0, gain (SE) |
| --- | --- | --- |
| 0.105 | -1618.3 (225.1) | 3717.4 (208.81) |
| 0.09375 | -1523.1 (220.5) | 3314.6 (203.97) |
| 0.0825 | -1395.5 (213.51) | 2901.1 (196.15) |
| 0.07125 | -1356.9 (195.49) | 2377.6 (177.99) |
| 0.06 | -1477.4 (165.82) | 1724.5 (149.74) |

The original endpoint change was 140.87 (168.6). The alternative change was -1993 (163.62). Their paired interaction was **-2133.8 (45.054)** in the same units.

| Original context, first versus last row | Generated state | Observation | Policy output | Score | Gain | Strict preference reversal |
| --- | --- | --- | --- | --- | --- | --- |
| Labels changed out of 512 | 0 | 0 | 512 | 512 | 512 | 112 |

Removing initial through riders reverses the sign of the mean policy comparison at every tested demand. Waiting on the platform and time aboard enter the same passenger-second total. A field evaluation needs through-rider loads and arrival rates at the same stops to interpret the holding rule.

[Machine-readable grid](second.json) · [Original protocol](../studies/second/protocol.json) · [Source model](../studies/second/operators.py) · [Independent generator and scoring](../studies/second/validation.py)
