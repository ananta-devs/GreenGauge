# Process Attribution Architecture

## 1. The Challenge of Arbitrary Multi-Process Tasks
A logical developer task (such as "Build GreenGauge") rarely resides within a single process. It typically spans:
1. Primary IDE (`Code.exe`)
2. Language Server (`node.exe` or `python.exe`)
3. Shell / Terminal (`WindowsTerminal.exe` / `pwsh.exe`)
4. Build tools and compilers (`python.exe`, `gcc.exe`, `pytest.exe`)

Because these applications do not share a single common ancestor process, traditional process-tree tools fail. GreenGauge allows the user to specify **multiple process roots**.

## 2. Process Tree Discovery Algorithm
For every registered root PID $r \in \mathcal{R}$:
1. Retrieve process identity tuple `(PID, create_time)`.
2. Discover all immediate and recursive child processes using `psutil.Process(r).children(recursive=True)`.
3. Filter out system processes and store every discovered descendant in the **Session Membership Map**.
4. During periodic sampling intervals:
   - Sample CPU user time, system time, and memory usage for all active members.
   - Detect newly spawned children and add them dynamically to the active set.
   - Retain records of exited processes so their historical CPU time is fully accounted for in the interval delta.

## 3. Handling PID Recycling on Windows
Windows frequently reuses PIDs when short-lived processes terminate. If a compiler process with PID `1420` exits, Windows may reassign PID `1420` seconds later to an unrelated process (e.g. Spotify or Windows Update).
GreenGauge solves this by evaluating:
$$\text{Identity}(p) = (p.\text{pid}, p.\text{create\_time})$$
If an active PID does not match the recorded creation timestamp, the entry is marked as exited and is not conflated with the new occupant of that PID.
