# Headway holding against demand-induced bunching

## GNNSection
ActInfPOMDP

## GNNVersionAndFlags
GNN v1

## ModelName
Headway holding against demand-induced bunching

## ModelAnnotation
Does headway regulation offset the arrival-load dwell feedback after a running-time shock? Holding uses the previous departure and thereby responds to unequal headways during a disturbance. Each node carries one structured episode. The score node is restricted to evaluation.

## StateSpaceBlock
running_time_shocks[1,type=float]
platform_arrival_and_preceding_departure[1,type=float]
stop_holds[1,type=float]
outcome[1,type=float]

## Connections
running_time_shocks>platform_arrival_and_preceding_departure
platform_arrival_and_preceding_departure>stop_holds
stop_holds>outcome
running_time_shocks>outcome

## InitialParameterization
stops=6
buses=4
headway=180
segment=340
demand=0.06
dwell_base=5
dwell_per_rider=1.8
shock=42
hold_cap=100
through=5

## Equations
platform_arrival_and_preceding_departure=observe(running_time_shocks)
stop_holds=decide(platform_arrival_and_preceding_departure)
outcome=score(running_time_shocks,stop_holds)

## Time
Dynamic
DiscreteTime
ModelTimeHorizon=1

## ActInfOntologyAnnotation
running_time_shocks=HiddenState
platform_arrival_and_preceding_departure=Observation
stop_holds=Action
outcome=Outcome

## Footer
The episode unfolds inside the declared operators. This graph describes the information available at their boundaries.
