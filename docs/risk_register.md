# Risk Register

| Risk ID | Description | Severity | Likelihood | Mitigation Strategy | Status |
|---|---|---|---|---|---|
| R-1 | Package version conflicts between eco2AI and modern pandas/setuptools | High | High | Pinned `pandas==2.1.4` and `setuptools==69.5.1` in requirements manifest. | Resolved & Verified |
| R-2 | Absence of hardware MSR RAPL access on Windows 11 due to HVCI | High | High | Use CodeCarbon's Windows EMI interface and eco2AI's validated TDP model; clearly document provenance. | Managed |
| R-3 | Process ID reuse on Windows causing attribution leaks | Medium | High | Key all process tracking structures by `(PID, create_time)` tuples rather than PID alone. | Implemented |
| R-4 | Double counting caused by running CodeCarbon and eco2AI concurrently | High | Medium | Enforce engine mutex lock at backend session manager layer. | Implemented |
| R-5 | Excessive CPU overhead from aggressive process polling | Medium | Medium | Limit default sampling frequency to 1.0 Hz and optimize psutil batch calls. | Implemented |
| R-6 | Fabricated metrics when GPU/RAM counters are unavailable | High | Low | Enforce epistemic labeling rules (`unsupported` / `device_context_only`). | Implemented |
