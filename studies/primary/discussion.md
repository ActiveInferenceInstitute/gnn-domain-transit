## Transfer holding with uncertain successor service

A short hold can avoid missed transfers, but its value depends on when an alternative bus actually leaves and whether it still has seats. The simulated interchange repeats a receiving departure followed by a limited-capacity successor. Riders carried over from an earlier cycle board before newly arriving transfers. At each decision the dispatcher knows the through load, the size and readiness time of the incoming group, and the current queue. The successor departure is drawn from two possible gaps. A binary message imperfectly predicts which gap will realize. The realized gap enters the event ledger only after the holding choice.

$$
G(h,s)=n_c(s-h)-n_i h

$$

Without capacity spill, the gross delay saving from a hold of length $h$ is $G$ for $n_c$ newly caught riders, $n_i$ riders already committed to departure, and a successor gap $s$. Capacity changes who boards at each departure and can leave riders for the next cycle. Both policies account for these queues with a common continuation estimate. The nominal arm uses a fixed successor gap, while the forecast arm updates the two-point gap distribution from the message and computes expected holding loss. The two arms can leave immediately or apply the same fixed hold.

Each comparison uses the same rider counts, readiness, and successor draws. The development condition gives dispatch weak messages, and the mechanism condition raises their accuracy. Stress reduces the available seats and increases transfer loads, testing how persistent spill changes the response to successor timing. We score accrued passenger time and record the additional time required for terminal clearance. The simulator assumes accurate feeder readiness and omits downstream vehicle responses. An empirical validation would join departure and load observations with timestamped archived dispatch messages, recalibrate their error distributions on earlier service days, and compare holds under a capacity-preserving randomized decision rule on held-out days. Queue counts would have to follow both riders who board and riders who stay behind. [@gavriilidou2019]
