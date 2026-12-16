## Headway regulation under dwell feedback

An uneven bus headway can become self-reinforcing as a late bus finds more waiting riders, boards for longer, and increases the separation ahead of it. The following bus faces lighter platform demand and can close the gap. We represent this mechanism on a corridor with no overtaking and a constant fluid arrival rate at each platform. Each bus incurs a stochastic segment running time before entering the stop. Its dwell increases with the number of passengers who have accumulated since the previous departure. The dispatch decision follows the computed base dwell. Timetable holding targets the published departure, while headway holding targets one nominal interval after its predecessor. Both hold within the same cap, and both obtain current arrival and predecessor departure timestamps.

$$
W(g)=\int_0^{g}\lambda u\,du=\frac{\lambda g^2}{2}

$$

In the fluid queue, (W(g)) gives the waiting area inside an interval (g) between departures at arrival rate (lambda). The cost sums these areas over a fixed evaluation window, counts accrued waiting for the remaining platform queue, and charges hold time to riders already aboard. A separate headway recovery diagnostic measures mean absolute deviation of internal gaps from the nominal cadence. A local equalization can reduce the two adjacent waiting triangles, while repeated holds can propagate lateness at the ends of the corridor or impose additional onboard costs.

We pair running-time disturbances across policies, compare low and moderate disturbance conditions, and stress the mechanism with both greater running-time variation and stronger dwell feedback. This design anticipates smaller internal gap errors under headway regulation while leaving the overall passenger-time benefit open. The fluid demand law, fixed through load and reference boundary departure simplify crowding and service recovery. An empirical test should estimate dwell and boarding sensitivity on earlier route days, freeze parameters, and use instrumented vehicles to obtain arrival, door and departure times on held-out route days. The key comparison would pair headway outcomes with time costs for both platform and onboard riders. [@berrebi2018]
