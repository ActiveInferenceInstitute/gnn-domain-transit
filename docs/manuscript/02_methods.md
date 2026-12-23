# Methods

The manuscript reports two linked paired simulation studies and the controls that probe their accounting. The transfer study asks whether a noisy successor forecast improves holds at a capacity-constrained interchange; the corridor study asks whether headway regulation offsets arrival-load dwell feedback after a running-time shock. Both use matched synthetic worlds, separate generator and evaluator implementations, and passenger-seconds as the common unit within each study. The units and policies of the two studies are not pooled. This section first summarizes the design, then defines the forecast and holding rules, the passenger ledger and the earlier controls, and finally states the prospective protocol and paired uncertainty estimator.

## Design at a glance

The design summary in [@tbl:design] covers both studies. The prospective protocol registers 512 paired labels per study and reuses each label across the mechanism, stress and restored settings; the registered primary estimate is the stress mean paired gain. Earlier development and held-out simulations, the independent validator, the exact grid and the terminal-recovery extension are separate evidence layers and are labeled as such throughout.

| Element | Transfer protection (Study I) | Headway regulation (Study II) |
|:--|:--|:--|
| Question | When does a noisy successor forecast improve holds across a recurring capacity-constrained queue? | Does headway regulation offset arrival-load dwell feedback after a running-time shock? |
| Unit of analysis | One matched synthetic interchange world pair; all arms share the same exogenous draws | One matched synthetic corridor world pair; all arms share the same exogenous draws |
| Policies and arms | Proposal `forecast_gap` updates a two-point successor-gap law from a noisy message; comparator `nominal_gap` uses the nominal gap; earlier controls also include headway dispatch and a nominal-successor ablation | Proposal `headway_hold` targets one nominal headway after the previous departure; comparator `timetable_hold` targets the published schedule; both observe current arrival and predecessor departure |
| Admissible information | Current time and schedule, through load, released queue, previous departure, successor flag and at most one released message from an unarrived feeder; no future arrivals or individual plans | Current arrival and schedule, preceding departure, stop count and dwell rule; no future running times or downstream states |
| Primary endpoint | Accrued passenger-seconds per interchange episode (lower is better) | Platform and holding passenger-seconds per corridor (lower is better) |
| Secondary endpoints | Recovery-adjusted passenger-seconds, wins, ties, losses, changed actions, restored-capacity contrast, terminal recovery difference | Recovery-adjusted gap error and passenger-time difference, wins, ties, losses, changed actions, restored-demand contrast |
| Prospective sample | 512 paired labels per study, common labels across mechanism, stress and restored; primary estimate is stress | 512 paired labels per study, common labels across mechanism, stress and restored; primary estimate is stress |
| Earlier controls | 64 development and 128 held-out generative worlds; 10 development worlds; 64 recovery-extension worlds; 504-cell exact grid per cadence; 10 message-shift worlds | 64 development, 128 mechanism and 128 stress worlds; 512 fresh independent-validation worlds per setting; exploratory 512-label grids |
| Uncertainty | Paired Monte Carlo SE over within-world differences; 95% intervals use 1.96 SE; 2,000-resample paired bootstrap for the recovery extension | Paired Monte Carlo SE over within-world differences; 95% intervals use 1.96 SE; descriptive posterior predictive probabilities in sensitivity summaries |

: Design summary for the two paired studies. The two studies use separate units and separate labels; they are never pooled. Primary inference is the prospective stress contrast. {#tbl:design}

The evidence map in [@fig:design] shows how the layers relate. Earlier development, held-out and independent-validation samples are retained as separate records, and the prospective protocol is analyzed on its own labels. Exploratory two-factor and margin analyses reuse the registered labels and are not independent replications.

![Evidence architecture of the two paired studies across four separate evidence layers: earlier controls and diagnostics (10-world pilot, 64-world recovery extension, 64/128-world forecast control, 504-cell exact grid per cadence), original paired studies, independent validation (512 fresh labels per study per setting), and the registered 512-label prospective protocol with exploratory reuses. Units are never pooled.](figures/design.png){#fig:design width=100% fig-alt="Evidence architecture diagram with Study I transfer protection and Study II headway regulation arranged in four layers: earlier controls and diagnostics (10-world development pilot with 3 policies and 1,352 rider records per policy, 64-world terminal recovery extension over 5 and 20 seats at 4 offsets, 64/128-world forecast control with 4 arms, and 504-cell exact grid per realized cadence); original paired studies (Study I interchange passenger-seconds, Study II corridor passenger-seconds, with recovery endpoints); independent validation (512 fresh labels per study per setting, second generator and evaluator, JAX and RxInfer checks); and the registered prospective protocol (512 shared labels per study, stress primary, restoration reusing labels, exploratory two-factor grids and margins reusing the same labels post hoc)."}

## Forecasting the cost of missing the bus

The new replay retains the two-route event engine. Regular development worlds use a 600-second published cadence and arrival jitter bounded by 55 seconds. Held-out worlds shorten the published cadence to 525 seconds and increase the jitter bound to 80 seconds. Candidate parameters remain fixed across seeds. Exogenous passengers and messages are drawn once per world and all arms use the same draws. The nominal policy retains its 600-second heuristic, even under the shorter public timetable. The headway and nominal-transfer policies are references. A fourth arm uses the candidate's readiness, count and accounting model while substituting the nominal successor interval.

The decision view is deliberately bounded. The observation boundary in [@def:dispatcher-information] fixes the admissible observation set used by the candidate and tested by replay.

::: {.definition #def:dispatcher-information title="Admissible dispatcher information"}
At a decision second $t$ for receiving vehicle $v$ on route $r$, the admissible observation set $\mathcal{I}_t$ contains the vehicle identity and route, current time and published arrival schedule, through occupancy, released queue count, the last completed departure on route $r$, a successor-availability flag, and at most one released message from a counterpart feeder that has not yet arrived. It excludes future realized arrivals, individual passenger destinations and plans, unreleased messages, and evaluator cost records. Two worlds that agree on $\mathcal{I}_t$ must induce the same action under a deterministic dispatcher.
:::

The candidate intersects three integer supports for readiness. The feeder schedule and jitter bound supply one support, the reported ETA and its error bound supply another, and continued eligibility of the feeder message implies that the feeder has not arrived. The posterior is uniform on their intersection. A binomial mixture over inbound loads supplies the count prior. The report likelihood enumerates five count errors with clipping at zero and capacity. The candidate averages the lesser of inferred transfers and free seats, so it does not treat a large message count as a promise of boarding. The next departure forecast averages the successor's timetable action over its arrival-jitter law. The true future arrival remains unavailable to the policy.

For each candidate hold $h$ above timetable hold $h_0$, let $G_h$ be the number of additional transfers brought forward, $T$ the prospective successor time, and $C_h$ the load already able to leave at $h_0$. The implemented forecast evaluates

$$
\widehat{\Delta}(h) = \mathbb E[G_h](\mathbb E[T]-h)-\mathbb E[C_h](h-h_0).
$$ {#eq:transit-forecast-hold}

The one-connection expression in [@eq:transit-forecast-hold] is the expected-gain approximation used by the candidate. Incumbents include any modeled transfers ready for the timetable departure as well as boarded and waiting riders with seats. The candidate retains its timetable hold if the report is missing, stale, inconsistent with the public readiness window, or provides no positive gain. This approximation excludes future local arrivals and uses the successor's timetable action, leaving full rider accounting to the replay. At the last bus, the horizon substitutes for the successor time. To test that accounting choice, a separate recovery score gives each route five seats starting 300 seconds after the cutoff, then every 600 seconds. It adds wait for riders already in the queue.

::: {.proposition #prop:transit-successor-expectation title="The value of a hold increases with the successor time"}
At fixed caught and incumbent counts, advancing the successor by $s$ seconds reduces the value of a hold by $Gs$, where $G$ riders board earlier because of that hold. Averaging the gain over two possible caught counts with fixed successor time is equivalent to using their weighted mean. The Lean results `shorter_successor_lowers_gain` and `expected_caught_gain` in `formal/Domain.lean` establish these conditional algebraic properties. The event replay separately evaluates the effects of queue changes.
:::

The statement in [@prop:transit-successor-expectation] is conditional on fixed counts and successor time; it does not claim that the full replay preserves those counts. The event engine allows changed boarding to alter later queues, and the empirical comparison therefore remains the paired replay.

## Details of the earlier synthetic controls

### Matched interchange

The interchange operates on integer seconds up to $H=3600$. Each of two routes supplies three 20-seat buses with scheduled arrivals 600 seconds apart, beginning at seconds 1500 and 1540. Independent pseudorandom streams generate inbound occupancy, rider dispositions and local entry times on one side and travel and estimate noise on the other. Each policy in a world receives the same passenger and travel realization. Inbound jitter lies within 55 seconds and onward ride jitter within 30 seconds of the corresponding published fixture parameter. Transferring riders walk for 12 seconds after alighting. Feeder messages are generated 100 seconds before the scheduled feeder arrival, released 45 seconds later and used while their generation age is at most 170 seconds. The reported ready time is the true ready time plus discrete uniform error of up to 18 seconds, and forecast counts are perturbed by up to two before clipping to bus capacity.

At a common second the replay processes all vehicle arrivals, all alighting, riders joining the boardable queue, decisions, boarding, then departures. Boarding assigns available seats first by ready time and then by rider identifier. A rider ready at departure can board and one ready a second later cannot. Vehicles in a phase are ordered by identifier. The decision view contains the actual arrival time of the receiving bus, its schedule, through load, the released queue count, previous departure time, successor flag and at most one available estimate, matching [@def:dispatcher-information]. Individual destinations and future realized arrivals stay in the evaluation trace.

### Corridor dynamics and policy

The corridor is analysed with a separate event model. An uneven bus headway can become self-reinforcing as a late bus finds more waiting riders, boards for longer, and increases the separation ahead of it. The following bus faces lighter platform demand and can close the gap. The corridor model represents this mechanism with 4 buses, 6 stops, a nominal headway of 180 seconds and a segment running time of 340 seconds, with no overtaking and a constant fluid arrival rate at each platform. Each bus incurs a stochastic segment running time before entering the stop. Its dwell is the base dwell of 5 seconds plus 1.8 seconds per passenger accumulated since the previous departure, within a hold cap of 100 seconds. The dispatch decision follows the computed base dwell. Timetable holding targets the published departure, while headway holding targets one nominal interval after its predecessor. Both hold within the same cap, and both obtain current arrival and predecessor departure timestamps. The development setting uses a running-time shock of 12; the mechanism setting uses the design defaults; the stress setting raises demand to 0.105, dwell per rider to 3 and the shock to 65.

In the fluid queue, the waiting area inside an interval of length $g$ between departures at arrival rate $\lambda$ is

$$
W(g)=\int_0^{g}\lambda u\,du=\frac{\lambda g^2}{2}.
$$ {#eq:m4b22549c2168}

The expression in [@eq:m4b22549c2168] gives the area under the arrival curve between two departures. The cost sums these areas over a fixed evaluation window, counts accrued waiting for the remaining platform queue, and charges hold time to riders already aboard. A separate headway recovery diagnostic measures mean absolute deviation of internal gaps from the nominal cadence. A local equalization can reduce the two adjacent waiting triangles, while repeated holds can propagate lateness at the ends of the corridor or impose additional onboard costs. The corridor keeps a fixed through load of 5 unless an exploratory analysis changes it. This fluid demand law, fixed through load and reference boundary departure simplify crowding and service recovery; the Discussion states the resulting limitations and an empirical test protocol.

### Interchange hold and transfer-aware rules

Let $t$ be the receiving arrival time and $s$ its scheduled arrival. Let $Q(x)$ select the smallest available hold at least $x$ from $\{0,30,60\}$, with saturation at 60. Timetable dispatch chooses $h_0=Q(s-t)$. Headway dispatch uses the last departure plus 600 seconds as its target, with the timetable rule for the first departure. The transfer-aware rule uses $h_0$ as its initial action. From the ETA $e$ of an eligible feeder, the rule forms a discrete uniform approximation on all 37 integer seconds around the estimate, including both endpoints, to the probability that the transfer is ready by time $t+h$:

$$
p(h)=\operatorname{clip}_{[0,1]}\left(\frac{t+h-e+19}{37}\right).
$$ {#eq:m17d6657da91f}

The probability in [@eq:m17d6657da91f] is the feasibility weight attached to a candidate hold, not a claim about the unknown realized ready time. Given through load $L$, queue $q$ and estimated transfer count $m$, the rule predicts transferable seats $g=\min(m,\max(0,20-L-q))$ and an incumbent load of $\ell=L+\min(q,20-L)$. With a later bus available it uses $B=600$ seconds for the prospective delay avoided by catching the present bus. At the final bus it uses $B=H-t$. The rule chooses the smallest hold maximizing the strictly positive approximate gain relative to $h_0$,

$$
G(h)=[p(h)-p(h_0)]gB-\ell(h-h_0),\qquad h\ge h_0 .
$$ {#eq:m5e0e79af3097}

The expression in [@eq:m5e0e79af3097] defines the finite hold menu comparison: the first term credits newly caught transfers, and the second charges the proposed additional hold to incumbents. The timetable action remains in force if there is no positive gain or the message is unavailable or stale. This forecasts only the additional gain over timetable dispatch and leaves later queues to the evaluator.

### Passenger ledger

The delay reference is immediate departure when a rider becomes ready at the interchange, with realized onward ride time held fixed for completed rides. For rider $i$, $r_i$ is arrival for a through rider or alighter and platform readiness for a local or transferring rider. Write $d_i$ for the assigned departure ($r_i$ for an alight-only trip, or $H$ for a stranded journey). Delay $w_i=d_i-r_i$ includes the through hold and accrued queueing. Walking before platform readiness and onward movement affect chronology and completion and contribute zero to this delay reference. We report $D=\sum_i w_i$ in passenger-seconds, $D/60$ in passenger-minutes, and a separate penalty score $D+600U$ for $U$ unresolved journeys. The delay is right-censored for riders still waiting at $H$.

The planned connection is the earliest published slot on the counterpart route at or after the feeder's published arrival plus walking. Each published arrival also serves as the departure target. A rider with such a reference misses it if allocated to a later bus on that route or left unresolved. A rider without a scheduled counterpart has no planned-connection opportunity and remains in delay and unresolved counts. The within-world 95th percentile uses the nearest rank across all riders, including zero-delay alighters, through riders and censored riders. Policy comparisons use descriptive means across the ten matched seed worlds and paired differences in the world totals.

### Service-end sensitivity

For each matched world let $\Delta D$ and $\Delta U$ be transfer-aware minus headway differences in accrued passenger-seconds and unresolved riders. We sweep the scorer's extra cost $\lambda$ in seconds per unresolved rider and evaluate $\Delta D + \lambda\Delta U$ on the published ledgers. This uses the same decision traces at every penalty. When the two sum differences have opposite signs, their ratio $-\sum\Delta D/\sum\Delta U$ gives the nonnegative penalty at which the mean scores tie. We report the mean score difference, counts of world-level wins and ties, and the break-even after omitting each world in turn.

### A controlled error in the message stream

The passive GNN control updates the probability of a binary connection risk after two reports and one latent transition. It has no seats or dispatch action. In the interchange the required quantity is the probability of readiness by a candidate departure time. We test the assumption that the dispatcher can center its uncertainty interval on the reported time. For each world we retain every sampled passenger and vehicle event, shift the ready-time estimate of every message by a common offset $\delta$, and leave release times, reported counts and the controller's assumed noise unchanged. The probability supplied to the gain calculation becomes

$$
p_{\delta}(h)=\frac{1}{37}\sum_{j=-18}^{18}\mathbf{1}\{e+\delta+j\le t+h\}.
$$ {#eq:m13d8750db01f}

The shifted probability in [@eq:m13d8750db01f] replaces the centered readiness probability with a shifted window while holding every physical input fixed. Offsets extend half a minute in each direction at fifteen-second spacing, including the unshifted case. A further control removes all messages. The controller must then reproduce timetable dispatch. We rerun the complete boarding process, compare hold durations by vehicle within each world and independently reconstruct each passenger ledger. All treatments use the same ten development worlds.

### What is a second measurement worth?

A late estimate updates the probability of a connection at risk. The dispatcher also needs the seat count and transfer load. A read has no direct interpretation in passenger-seconds.

We use an auxiliary binary model to separate the value of deciding *when* to read from the value of a particular domain policy. The reference emission channel is offered once on either side of its state transition. Each observation has an illustrative base fee of 0.05 nats. A skipped read leaves the belief unchanged at that instant. Let $b$ be the predicted probability of the first state at the final opportunity, $H$ binary entropy in nats and $c$ the price of the final reading. If $b_y$ denotes the posterior after observing $y$, the minimum expected terminal loss is

$$
V(b)=\min\left\{H(b),\ c+\sum_{y:\,p(y)>0}p(y)H(b_y)\right\}.
$$ {#eq:m8f4953e2faf6}

The recursion in [@eq:m8f4953e2faf6] compares stopping with buying the final reading and propagating each posterior. We compare buying the first reading with skipping it, adding the first fee only on purchase. We integrate over all possible reports and propagate each posterior through the transition before evaluating $V$. A fixed schedule commits to both decisions at the outset. Independent enumeration of hidden paths checks the solution for every fee pair. Both fees scale together from zero through eight times their base values.

### Extending the ledger with recovery departures

::: {.definition #def:recovery-delay title="Recovery-adjusted interchange delay"}
Accrued interchange delay is all queue waiting and onboard holding through the original service cutoff. Recovery-adjusted delay adds the waiting after the cutoff until each terminal passenger boards a designated recovery vehicle. Both measures use passenger-seconds.
:::

For a route with $n$ passengers in the terminal queue, use fixed empty recovery vehicles of capacity $b$, the first departing $s$ seconds after cutoff and subsequent vehicles at headway $h$. The FIFO rider of rank $j$ (beginning at zero) waits an additional $s+h\lfloor j/b\rfloor$ seconds. Let $A_\pi$ be accrued interchange delay under policy $\pi$ and $n_{\pi,r}$ the final queue on route $r$. Then recovery-adjusted delay has the form

$$
D_\pi(b,s)=A_\pi + s\sum_r n_{\pi,r}
 + h\sum_r\sum_{j=0}^{n_{\pi,r}-1}\lfloor j/b\rfloor .
$$ {#eq:recovery-delay}

::: {.proposition #prop:recovery-penalty title="When a scalar penalty equals recovery wait"}
At fixed recovery headway, the difference in recovery-adjusted delay between two policies is affine in the first recovery departure offset $s$. When every terminal queue fits on the first recovery vehicle, the score equals accrued delay plus $s$ per terminal passenger. If a route needs additional departures, a count penalty omits the accumulated wait for later recovery vehicles.
:::

To prove [@prop:recovery-penalty], count the full preceding vehicles for each passenger to obtain the floor term in [@eq:recovery-delay]. The term is independent of $s$, and vanishes when all ranks are smaller than $b$. For example, a route with seven terminal passengers, five seats and a 600-second recovery headway adds $7s+1200$ passenger-seconds; with the 300-second first departure used in the extension this equals $7\times300+1200=3300$ for that route, and adding the second route's one passenger gives $8\times300+2\times600=3600$ passenger-seconds in total. The last two passengers on the longer route each wait an additional headway.

We used 64 matched generated worlds to compare transfer-aware and headway control. Both used their original pre-cutoff dispatch rules and exogenous journeys. On each route the fixed recovery departures clear the existing FIFO queue, admit no new arrivals, and add waiting only through recovery boarding. The first departure was tested at 0, 300, 600 and 1,200 seconds after the cutoff, with either five or twenty seats per route and a 600-second recovery headway. This changes the evaluator ledger after dispatch. Passenger matching uses stable IDs and passenger cohorts come from the shared world. We bootstrapped paired world totals 2,000 times with a fixed seed. Riders within a bus or queue remain in the same resample.

### Exact one-connection hold stress test

We run the same event engine in a one-connection microcase with 0 to 20 through riders, a feeder group of 0, 1, 2 or 4 riders, and no local queue. Transfer readiness lies one second before, at, or one second after the 30- and 60-second departures. The public forecast gives the true ready time and group size. This zero-error limit is an intervention on the typed simulator configuration. The original fixture still uses its admitted positive-error range. We cross each grid with a realized successor arriving 550, 600 or 650 seconds after the initial bus. Dispatch uses its fixed 600-second nominal headway throughout.

In the matched timetable controls we shift only the first bus's scheduled departure to realize each hold. We compare the selected hold with immediate departure and the best fixed hold when evaluated using realized passenger waits. The successor clock is used by the evaluator. It is unavailable to the original policy when choosing the hold.

::: {.proposition #prop:transit-caught-hold title="Exact net gain from a focal hold"}
Let $h$ be the focal hold, $T$ the realized time from immediate departure to the successor, $G$ the number of transfers brought forward to the held bus, and $C$ the number of incumbent riders whose departure is delayed. Assume the successor has room for transfers who miss the first bus and no other departures change. The exact saving is $G(T-h)-Ch$, and it is strictly positive exactly when $GT>(G+C)h$. If the gross heuristic credits $GT$ to caught riders, it overstates the saving at that same headway by $Gh$.
:::

The inclusive departure event and capacity rule determine $G$. A rider who becomes ready at departure competes for a seat, and one who is ready a second later cannot board that vehicle. Every fixed-hold ledger is checked against [@prop:transit-caught-hold] before comparing the dispatch policy.

::: {.proposition #prop:nominal-gross-bias title="Overstatement by the nominal gross-headway heuristic"}
Let $G$ transfers be brought forward by a hold of $h$ seconds, let $C$ incumbents have their departure delayed by $h$, and let the realized successor gap be $S$ seconds while the nominal headway is $N$. The exact net saving is $G(S-h)-Ch$, whereas the gross heuristic that credits $GN$ to caught riders and charges $Ch$ to incumbents reports $GN-Ch$. The heuristic overstates the exact saving by $G[(N-S)+h]$, combining the timetable mismatch $N-S$ with the withheld hold $h$. With $N=600$, $S=550$, $h=30$ and $G=1$, the overstatement is $80$ passenger-seconds: the rule estimates a $30$ passenger-second saving while the realized change is a $50$ passenger-second loss. The Lean theorem `nominal_gross_bias` in `formal/Domain.lean` establishes the identity, and the grid witness in `evidence/domain-check.json` reproduces the numerical case.
:::

The identity in [@prop:nominal-gross-bias] isolates the accounting error behind the perfect-forecast witness. It is an algebraic identity conditional on fixed counts; it does not include queue feedback from changed boardings or subsequent buses. The exact grid in Results evaluates those finite cells separately.

## Independent simulation protocol

The validation protocol separates the aims, data-generating mechanisms, estimands, methods and performance measures [@morris2019simulation]. A second implementation draws each world. Both policies receive the same admissible observations. A second evaluator reconstructs charges and recovery from the realized decisions. The experiment shares model assumptions and policy definitions with the earlier study.

Let $g_{ic}$ be the score gain for world $i$ in condition $c$, oriented so a benefit is positive. Each label is reused across the mechanism and stress conditions. The unit of uncertainty is the paired world. For $n=512$ we estimate the change in effect and its Monte Carlo variance by

$$
d_i = g_{i,S}-g_{i,M}, \qquad
\widehat{\Delta}=\frac{1}{n}\sum_{i=1}^{n}d_i, \qquad
\widehat{\mathrm{Var}}(\widehat{\Delta}) =
\frac{\sum_{i=1}^{n}(d_i-\widehat{\Delta})^2}{n(n-1)}.
$$ {#eq:m5e24285ad9e2}

The estimator in [@eq:m5e24285ad9e2] retains within-label dependence. Differences between settings can combine several changes to the world law. Sensitivity checks using development labels isolate particular changes. Uncertainty about a real population or a misspecified simulator is outside this calculation.

For the registered prospective protocol, the stress mean paired gain is the primary estimate; the mechanism gain, stress-minus-mechanism difference, restoration-minus-stress difference and recovery endpoint difference are secondary outcomes. Wins, ties, losses and changed action records are reported separately. A single-factor restoration changes one stressed factor back to its mechanism value while reusing the same label and contributes no extra independent observation. Exploratory two-factor analyses, margins and targeted omission analyses are reported in the Discussion and explicitly reuse registered labels.
