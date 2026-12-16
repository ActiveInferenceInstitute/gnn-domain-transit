# Methods

## Forecasting the cost of missing the bus

The new replay retains the two-route event engine. Regular development worlds use a 600-second published cadence and arrival jitter bounded by 55 seconds. Held-out worlds shorten the published cadence to 525 seconds and increase the jitter bound to 80 seconds. Candidate parameters remain fixed across seeds. Exogenous passengers and messages are drawn once per world and all arms use the same draws. The nominal policy retains its 600-second heuristic, even under the shorter public timetable. The headway and nominal-transfer policies are references. A fourth arm uses the candidate's readiness, count and accounting model while substituting the nominal successor interval.

The candidate intersects three integer supports for readiness. The feeder schedule and jitter bound supply one support, the reported ETA and its error bound supply another, and continued eligibility of the feeder message implies that the feeder has not arrived. The posterior is uniform on their intersection. A binomial mixture over inbound loads supplies the count prior. The report likelihood enumerates five count errors with clipping at zero and capacity. The candidate averages the lesser of inferred transfers and free seats, so it does not treat a large message count as a promise of boarding. The next departure forecast averages the successor's timetable action over its arrival-jitter law. The true future arrival remains unavailable to the policy.

For each candidate hold $h$ above timetable hold $h_0$, let $G_h$ be the number of additional transfers brought forward, $T$ the prospective successor time, and $C_h$ the load already able to leave at $h_0$. The implemented forecast evaluates

$$
\widehat{\Delta}(h) = \mathbb E[G_h](\mathbb E[T]-h)-\mathbb E[C_h](h-h_0).
$$ {#eq:transit-forecast-hold}

Incumbents include any modeled transfers ready for the timetable departure as well as boarded and waiting riders with seats. The candidate retains its timetable hold if the report is missing, stale, inconsistent with the public readiness window, or provides no positive gain. This one-connection approximation excludes future local arrivals and uses the successor's timetable action, leaving full rider accounting to the replay. At the last bus, the horizon substitutes for the successor time. To test that accounting choice, a separate recovery score gives each route five seats starting 300 seconds after the cutoff, then every 600 seconds. It adds wait for riders already in the queue.

::: {#prop:transit-successor-expectation .proposition title="The value of a hold increases with the successor time"}
At fixed caught and incumbent counts, advancing the successor by $s$ seconds reduces the value of a hold by $Gs$, where $G$ riders board earlier because of that hold. Averaging the gain over two possible caught counts with fixed successor time is equivalent to using their weighted mean. The Lean results establish these conditional algebraic properties. The event replay separately evaluates the effects of queue changes.
:::

## Details of the earlier synthetic controls

## Matched interchange

The interchange operates on integer seconds up to $H=3600$. Each of two routes supplies three 20-seat buses with scheduled arrivals 600 seconds apart, beginning at seconds 1500 and 1540. Independent pseudorandom streams generate inbound occupancy, rider dispositions and local entry times on one side and travel and estimate noise on the other. Each policy in a world receives the same passenger and travel realization. Inbound jitter lies within 55 seconds and onward ride jitter within 30 seconds of the corresponding published fixture parameter. Transferring riders walk for 12 seconds after alighting. Feeder messages are generated 100 seconds before the scheduled feeder arrival, released 45 seconds later and used while their generation age is at most 170 seconds. The reported ready time is the true ready time plus discrete uniform error of up to 18 seconds, and forecast counts are perturbed by up to two before clipping to bus capacity.

At a common second the replay processes all vehicle arrivals, all alighting, riders joining the boardable queue, decisions, boarding, then departures. Boarding assigns available seats first by ready time and then by rider identifier. A rider ready at departure can board and one ready a second later cannot. Vehicles in a phase are ordered by identifier. The decision view contains the actual arrival time of the receiving bus, its schedule, through load, the released queue count, previous departure time, successor flag and at most one available estimate. Individual destinations and future realized arrivals stay in the evaluation trace.

## Hold rules

Let $t$ be the receiving arrival time and $s$ its scheduled arrival. Let $Q(x)$ select the smallest available hold at least $x$ from $\{0,30,60\}$, with saturation at 60. Timetable dispatch chooses $h_0=Q(s-t)$. Headway dispatch uses the last departure plus 600 seconds as its target, with the timetable rule for the first departure. The transfer-aware rule uses $h_0$ as its initial action. From the ETA $e$ of an eligible feeder, the rule forms a discrete uniform approximation on all 37 integer seconds around the estimate, including both endpoints, to the probability that the transfer is ready by time $t+h$,

$$
p(h)=\operatorname{clip}_{[0,1]}\left(\frac{t+h-e+19}{37}\right).
$$ {#eq:m17d6657da91f}

Given through load $L$, queue $q$ and estimated transfer count $m$, the rule predicts transferable seats $g=\min(m,\max(0,20-L-q))$ and an incumbent load of $\ell=L+\min(q,20-L)$. With a later bus available it uses $B=600$ seconds for the prospective delay avoided by catching the present bus. At the final bus it uses $B=H-t$. The rule chooses the smallest hold maximizing the strictly positive approximate gain relative to $h_0$,

$$
G(h)=[p(h)-p(h_0)]gB-\ell(h-h_0),\qquad h\ge h_0 .
$$ {#eq:m5e0e79af3097}

The timetable action remains in force if there is no positive gain or the message is unavailable or stale. This forecasts only the additional gain over timetable dispatch and leaves later queues to the evaluator.

## Passenger ledger

The delay reference is immediate departure when a rider becomes ready at the interchange, with realized onward ride time held fixed for completed rides. For rider $i$, $r_i$ is arrival for a through rider or alighter and platform readiness for a local or transferring rider. Write $d_i$ for the assigned departure, $r_i$ for an alight-only trip, or $H$ for a stranded journey. Delay $w_i=d_i-r_i$ includes the through hold and accrued queueing. Walking before platform readiness and onward movement affect chronology and completion and contribute zero to this delay reference. We report $D=\sum_i w_i$ in passenger-seconds, $D/60$ in passenger-minutes, and a separate penalty score $D+600U$ for $U$ unresolved journeys. The delay is right-censored for riders still waiting at $H$.

The planned connection is the earliest published slot on the counterpart route at or after the feeder’s published arrival plus walking. Each published arrival also serves as the departure target. A rider with such a reference misses it if allocated to a later bus on that route or left unresolved. A rider without a scheduled counterpart has no planned-connection opportunity and remains in delay and unresolved counts. The within-world 95th percentile uses the nearest rank across all riders, including zero-delay alighters, through riders and censored riders. Policy comparisons use descriptive means across the ten matched seed worlds and paired differences in the world totals.

## Service-end sensitivity

For each matched world let $\Delta D$ and $\Delta U$ be transfer-aware minus headway differences in accrued passenger-seconds and unresolved riders. We sweep the scorer's extra cost $\lambda$ in seconds per unresolved rider and evaluate $\Delta D + \lambda\Delta U$ on the published ledgers. This uses the same decision traces at every penalty. When the two sum differences have opposite signs, their ratio $-\sum\Delta D/\sum\Delta U$ gives the nonnegative penalty at which the mean scores tie. We report the mean score difference, counts of world-level wins and ties, and the break-even after omitting each world in turn.

## A controlled error in the message stream

The passive GNN control updates the probability of a binary connection risk after two reports and one latent transition. It has no seats or dispatch action. In the interchange the required quantity is the probability of readiness by a candidate departure time. We test the assumption that the dispatcher can center its uncertainty interval on the reported time. For each world we retain every sampled passenger and vehicle event, shift the ready-time estimate of every message by a common offset $\delta$, and leave release times, reported counts and the controller's assumed noise unchanged. The probability supplied to the gain calculation becomes

$$
p_{\delta}(h)=\frac{1}{37}\sum_{j=-18}^{18}\mathbf{1}\{e+\delta+j\le t+h\}.
$$ {#eq:m13d8750db01f}

Offsets extend half a minute in each direction at fifteen-second spacing, including the unshifted case. A further control removes all messages. The controller must then reproduce timetable dispatch. We rerun the complete boarding process, compare hold durations by vehicle within each world and independently reconstruct each passenger ledger. All treatments use the same ten development worlds.

## What is a second measurement worth?

A late estimate updates the probability of a connection at risk. The dispatcher also needs the seat count and transfer load. A read has no direct interpretation in passenger-seconds.

We use an auxiliary binary model to separate the value of deciding *when* to read from the value of a particular domain policy. The reference emission channel is offered once on either side of its state transition. Each observation has an illustrative base fee of 0.05 nats. A skipped read leaves the belief unchanged at that instant. Let $b$ be the predicted probability of the first state at the final opportunity, $H$ binary entropy in nats and $c$ the price of the final reading. If $b_y$ denotes the posterior after observing $y$, the minimum expected terminal loss is

$$
V(b)=\min\left\{H(b),\ c+\sum_{y:\,p(y)>0}p(y)H(b_y)\right\}.
$$ {#eq:m8f4953e2faf6}

We compare buying the first reading with skipping it, adding the first fee only on purchase. We integrate over all possible reports and propagate each posterior through the transition before evaluating $V$. A fixed schedule commits to both decisions at the outset. Independent enumeration of hidden paths checks the solution for every fee pair. Both fees scale together from zero through eight times their base values.

## Extending the ledger with recovery departures

::: {#def:recovery-delay .definition title="Recovery-adjusted interchange delay"}
Accrued interchange delay is all queue waiting and onboard holding through the original service cutoff. Recovery-adjusted delay adds the waiting after the cutoff until each terminal passenger boards a designated recovery vehicle. Both measures use passenger-seconds.
:::

For a route with $n$ passengers in the terminal queue, use fixed empty recovery vehicles of capacity $b$, the first departing $s$ seconds after cutoff and subsequent vehicles at headway $h$. The FIFO rider of rank $j$ (beginning at zero) waits an additional $s+h\lfloor j/b\rfloor$ seconds. Let $A_\pi$ be accrued interchange delay under policy $\pi$ and $n_{\pi,r}$ the final queue on route $r$. Then [@def:recovery-delay] has the form

$$
D_\pi(b,s)=A_\pi + s\sum_r n_{\pi,r}
 + h\sum_r\sum_{j=0}^{n_{\pi,r}-1}\lfloor j/b\rfloor .
$$ {#eq:recovery-delay}

::: {#prop:recovery-penalty .proposition title="When a scalar penalty equals recovery wait"}
At fixed recovery headway, the difference in recovery-adjusted delay between two policies is affine in the first recovery departure offset $s$. When every terminal queue fits on the first recovery vehicle, the score equals accrued delay plus $s$ per terminal passenger. If a route needs additional departures, a count penalty omits the accumulated wait for later recovery vehicles.
:::

To prove [@prop:recovery-penalty], count the full preceding vehicles for each passenger to obtain the floor term in [@eq:recovery-delay]. The term is independent of $s$, and vanishes when all ranks are smaller than $b$. For example, a route with seven terminal passengers, five seats and a 600-second recovery headway adds $7s+1200$ passenger-seconds. The last two passengers each wait an additional headway.

We used 64 matched generated worlds to compare transfer-aware and headway control. Both used their original pre-cutoff dispatch rules and exogenous journeys. On each route the fixed recovery departures clear the existing FIFO queue, admit no new arrivals, and add waiting only through recovery boarding. The first departure was tested at 0, 300, 600 and 1,200 seconds after the cutoff, with either five or twenty seats per route and a 600-second recovery headway. This changes the evaluator ledger after dispatch. Passenger matching uses stable IDs and passenger cohorts come from the shared world. We bootstrapped paired world totals 2,000 times with a fixed seed. Riders within a bus or queue remain in the same resample.

## Exact one-connection hold stress test

We run the same event engine in a one-connection microcase with 0 to 20 through riders, a feeder group of 0, 1, 2 or 4 riders, and no local queue. Transfer readiness lies one second before, at, or one second after the 30- and 60-second departures. The public forecast gives the true ready time and group size. This zero-error limit is an intervention on the typed simulator configuration. The original fixture still uses its admitted positive-error range. We cross each grid with a realized successor arriving 550, 600 or 650 seconds after the initial bus. Dispatch uses its fixed 600-second nominal headway throughout.

In the matched timetable controls we shift only the first bus's scheduled departure to realize each hold. We compare the selected hold with immediate departure and the best fixed hold when evaluated using realized passenger waits. The successor clock is used by the evaluator. It is unavailable to the original policy when choosing the hold.

::: {#prop:transit-caught-hold .proposition title="Exact net gain from a focal hold"}
Let $h$ be the focal hold, $T$ the realized time from immediate departure to the successor, $G$ the number of transfers brought forward to the held bus, and $C$ the number of incumbent riders whose departure is delayed. Assume the successor has room for transfers who miss the first bus and no other departures change. The exact saving is $G(T-h)-Ch$, and it is strictly positive exactly when $GT>(G+C)h$. If the gross heuristic credits $GT$ to caught riders, it overstates the saving at that same headway by $Gh$.
:::

The inclusive departure event and capacity rule determine $G$. A rider who becomes ready at departure competes for a seat, and one who is ready a second later cannot board that vehicle. Every fixed-hold ledger is checked against [@prop:transit-caught-hold] before comparing the dispatch policy.

## Independent simulation protocol

The validation protocol separates the aims, data-generating mechanisms, estimands, methods and performance measures [@morris2019simulation]. A second implementation draws each world. Both policies receive the same admissible observations. A second evaluator reconstructs charges and recovery from the realized decisions. The experiment shares model assumptions and policy definitions with the earlier study.

Let $g_{ic}$ be the score gain for world $i$ in condition $c$, oriented so a benefit is positive. Each label is reused across the mechanism and stress conditions. The unit of uncertainty is the paired world. For $n=512$ we estimate the change in effect and its Monte Carlo variance by

$$
d_i = g_{i,S}-g_{i,M}, \qquad
\widehat{\Delta}=\frac{1}{n}\sum_{i=1}^{n}d_i, \qquad
\widehat{\mathrm{Var}}(\widehat{\Delta}) =
\frac{\sum_{i=1}^{n}(d_i-\widehat{\Delta})^2}{n(n-1)}.
$$ {#eq:m5e24285ad9e2}

This estimator retains within-label dependence. Differences between settings can combine several changes to the world law. Sensitivity checks using development labels isolate particular changes. Uncertainty about a real population or a misspecified simulator is outside this calculation.
