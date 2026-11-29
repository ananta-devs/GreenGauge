# ADR-003: Task Attribution Engine and Process Identity

## Status
Accepted

## Context
CodeCarbon and eco2AI cannot attach post-hoc to arbitrary external Windows process trees. Real user tasks (e.g. VS Code, shell, compiler, tests) span multiple independent process roots. Furthermore, Windows rapidly recycles Process IDs upon process termination, introducing collision risks.

## Decision
1. Define a logical task as an arbitrary collection of process roots.
2. Uniquely key every process by `(PID, create_time)` rather than PID alone.
3. Automatically discover and track dynamic child and descendant processes.
4. Calculate task CPU energy via the proportional active CPU time ratio:
   $\alpha_{cpu} = \frac{\Delta \tau_{task}}{\Delta \tau_{host}}$.
5. Apportion RAM energy based on memory footprint ratio $\frac{\overline{M}_{task}}{M_{total}}$.
6. Mark unallocated or integrated GPU energy as non-attributable rather than fabricating metrics.

## Consequences
- Accurate attribution even when processes spawn and exit intermittently.
- Complete resilience against Windows PID recycling collisions.
- Transparent distinction between measured and modeled components.
