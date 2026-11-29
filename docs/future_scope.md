# Future Scope

1. **Linux and macOS Native Adapters:** Implement Linux `powercap` RAPL and macOS `powermetrics` adapters to broaden cross-platform coverage.
2. **Windows ETW Kernel Event Tracing:** Integrate Windows Event Tracing for kernel-level process start/stop event callbacks, replacing polling loops.
3. **Discrete Intel / AMD GPU Telemetry:** Integrate vendor-specific SDKs (e.g. Intel oneAPI Level Zero, AMD ROCm/ADL) for discrete non-NVIDIA GPUs.
4. **CI/CD Integration Plugin:** Build a GitHub Actions / GitLab CI runner plugin to measure build and test suite carbon emissions during automated pipelines.
5. **Dynamic Machine-Learning Optimization:** Automatically suggest energy-efficient hyperparameters based on empirical energy-versus-accuracy Pareto frontiers.
