# Experiment Protocol & Benchmark Standards

## 1. Benchmarking Principles
To evaluate measurement engines and attribution models without bias, all validation experiments adhere to the following protocol:

1. **Sequential Execution:** CodeCarbon and eco2AI are never run concurrently on the same hardware workload. Workloads are executed sequentially under identical configuration parameters.
2. **Warm-up and Idle Baseline:** A 2-second stabilization period precedes each test to measure background baseline power.
3. **Reproducible Workload Profiles:**
   - **Workload A (CPU Matrix Math):** Double-precision matrix multiplications using NumPy ($N=2000$).
   - **Workload B (Data Processing):** Pandas DataFrame transformations, aggregations, and rolling windows on synthetic financial time series.
   - **Workload C (Multi-Process Tree):** Multi-process compute tasks using Python `multiprocessing` or subprocess trees to test dynamic descendant discovery.
   - **Workload D (Machine Learning):** Random Forest classifier training on synthetic multi-class datasets using `scikit-learn`.
4. **Data Preservation:** Raw CSV outputs from both engines are preserved verbatim in `backend/results/` alongside normalized JSON artifacts.
