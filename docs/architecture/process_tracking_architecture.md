# Process Tracking Architecture

## 1. Process Identity Model
In Windows, process IDs are non-unique across time. To provide bulletproof identity preservation, GreenGauge defines a process by its composite identity:
$$\text{Key} = (\text{pid}, \text{create\_time})$$

## 2. Multi-Root Relationship Graph
A task consists of a set of root processes $\mathcal{R} = \{r_1, r_2, \dots, r_m\}$.
At any sampling time $t$, the task process set $\mathcal{P}_{task}(t)$ is defined as:
$$\mathcal{P}_{task}(t) = \bigcup_{r \in \mathcal{R}} \left( \{r\} \cup \text{Descendants}(r, t) \right)$$

## 3. Lifecycle & Event Handling
1. **Process Discovery:** The sampler enumerates children using `psutil.Process.children(recursive=True)`.
2. **Dynamic Child Addition:** When a root process spawns a compiler or test runner, the child is detected on the next sampling tick and added to $\mathcal{P}_{task}$.
3. **Graceful Process Exit:** When a process in $\mathcal{P}_{task}$ terminates, its final CPU times and lifetime duration are recorded. It is marked as `exited`, preventing loss of accumulated CPU time.
4. **Access-Denied Defense:** System-level processes inaccessible due to Windows access control restrictions are bypassed gracefully without raising unhandled exceptions.
