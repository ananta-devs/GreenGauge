# Hardware Compatibility Report

## 1. Baseline Development Environment
Hardware detection executed via `codecarbon detect` and GreenGauge's internal hardware detector on the target development laptop produced the following verified specifications:

- **Operating System:** Microsoft Windows 11 Home / Pro (Build 10.0.26300)
- **CPU Model:** 12th Gen Intel(R) Core(TM) i5-1235U
- **Core Configuration:** 10 physical cores (2 Performance-cores, 8 Efficient-cores), 12 logical execution threads
- **Base / Max Frequency:** 1.30 GHz / 4.40 GHz
- **Thermal Design Power (TDP):** 15.0 Watts (PL1 base), up to 55 Watts (PL2 turbo)
- **RAM Capacity:** 16 GB DDR4/DDR5 (15.68 GB usable)
- **GPU Configuration:** Integrated Intel Iris Xe Graphics (PCI device id: 8086:46A8)
- **Discrete GPU:** None detected (0 NVIDIA GPUs available)

## 2. Energy Monitoring Interfaces Available
1. **Windows Energy Meter Interface (Windows EMI / RAPL):**
   - *Status:* Supported and active via CodeCarbon.
   - *Capability:* Reports CPU Package and Core power/energy deltas via OS counters without requiring insecure third-party kernel drivers.
2. **Direct Intel MSR / WinRing0:**
   - *Status:* Inaccessible due to Windows 11 Hypervisor-Protected Code Integrity (HVCI).
3. **Discrete GPU NVML:**
   - *Status:* Not present on current hardware. GreenGauge marks GPU energy as *Integrated/Unallocated*.
4. **RAM Power:**
   - *Status:* Measured via CodeCarbon empirical model (~10W nominal for 16GB).
