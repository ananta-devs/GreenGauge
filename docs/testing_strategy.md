# Testing Strategy

## 1. Test Architecture
GreenGauge tests are organized into three layers:

```text
backend/tests/
├── unit/           # Fast isolated unit tests with mocked psutil and engine adapters
├── integration/    # Multi-component integration tests (process tree discovery + attribution)
└── hardware/       # Live hardware smoke tests executing real CodeCarbon, eco2AI, and psutil
```

## 2. Testing Principles
1. **Never weaken or skip tests:** If a test fails, it indicates an architectural defect or missing dependency.
2. **Deterministic Attribution Unit Tests:** Attribution formulas are tested against known synthetic interval numbers with mathematical edge cases (e.g. zero CPU time, task CPU exceeding host CPU due to race conditions, divide-by-zero, PID recycling).
3. **Mutual Exclusion Testing:** Explicit tests verify that starting a second tracking session while one is active raises an exception.
4. **PID Reuse Resilience:** Tests simulate process termination followed by PID reuse with a differing creation timestamp.
