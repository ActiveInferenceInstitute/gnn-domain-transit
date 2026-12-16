# Transfer holding with successor uncertainty

## GNNSection
ActInfPOMDP

## GNNVersionAndFlags
GNN v1

## ModelName
Transfer holding with successor uncertainty

## ModelAnnotation
When does a noisy successor forecast improve holds across a recurring capacity-constrained queue? Update the two-point successor law from a noisy dispatch message and retain capacity overflow. Each node carries one structured episode. The score node is restricted to evaluation.

## StateSpaceBlock
successor_gaps[1,type=float]
dispatch_message_and_queue[1,type=float]
hold_schedule[1,type=float]
outcome[1,type=float]

## Connections
successor_gaps>dispatch_message_and_queue
dispatch_message_and_queue>hold_schedule
hold_schedule>outcome
successor_gaps>outcome

## InitialParameterization
cycles=8
cycle=600
capacity=12
successor_capacity=8
hold=35
short_gap=120
long_gap=470
nominal=300
late_rate=0.55
message_accuracy=0.85
transfer_max=13
through_max=10

## Equations
dispatch_message_and_queue=observe(successor_gaps)
hold_schedule=decide(dispatch_message_and_queue)
outcome=score(successor_gaps,hold_schedule)

## Time
Dynamic
DiscreteTime
ModelTimeHorizon=1

## ActInfOntologyAnnotation
successor_gaps=HiddenState
dispatch_message_and_queue=Observation
hold_schedule=Action
outcome=Outcome

## Footer
The episode unfolds inside the declared operators. This graph describes the information available at their boundaries.
