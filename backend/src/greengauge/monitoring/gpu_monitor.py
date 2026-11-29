"""GPU resource monitoring with NVML fallback."""

import time
from typing import Dict, Any, List, Optional
from pydantic import BaseModel

import warnings
with warnings.catch_warnings():
    warnings.simplefilter("ignore", category=FutureWarning)
    try:
        import pynvml
    except (ImportError, Exception):
        pynvml = None


class GPUDeviceSnapshot(BaseModel):
    device_id: int
    name: str
    utilization_percent: float
    memory_used_mb: float
    power_watts: Optional[float] = None


class GPUSnapshot(BaseModel):
    timestamp: float
    devices: List[GPUDeviceSnapshot]
    is_supported: bool
    notes: str


class GPUMonitor:
    """Monitors GPU devices when supported, cleanly reporting fallback for integrated GPUs."""

    def __init__(self):
        self._nvml_available = False
        if pynvml:
            try:
                pynvml.nvmlInit()
                self._nvml_available = True
            except Exception:
                self._nvml_available = False

    def sample(self) -> GPUSnapshot:
        if not self._nvml_available or not pynvml:
            return GPUSnapshot(
                timestamp=time.time(),
                devices=[],
                is_supported=False,
                notes="Integrated graphics or NVML unavailable. GPU power is unallocated.",
            )

        devices = []
        try:
            count = pynvml.nvmlDeviceGetCount()
            for i in range(count):
                handle = pynvml.nvmlDeviceGetHandleByIndex(i)
                name = pynvml.nvmlDeviceGetName(handle)
                if isinstance(name, bytes):
                    name = name.decode("utf-8")
                util = pynvml.nvmlDeviceGetUtilizationRates(handle)
                mem = pynvml.nvmlDeviceGetMemoryInfo(handle)
                power = None
                try:
                    power = pynvml.nvmlDeviceGetPowerUsage(handle) / 1000.0  # mW to W
                except Exception:
                    pass
                devices.append(
                    GPUDeviceSnapshot(
                        device_id=i,
                        name=name,
                        utilization_percent=float(util.gpu),
                        memory_used_mb=round(mem.used / (1024 ** 2), 2),
                        power_watts=power,
                    )
                )
            return GPUSnapshot(
                timestamp=time.time(),
                devices=devices,
                is_supported=True,
                notes="Discrete NVIDIA GPU monitored via NVML.",
            )
        except Exception as e:
            return GPUSnapshot(
                timestamp=time.time(),
                devices=[],
                is_supported=False,
                notes=f"NVML read error: {e}",
            )

    def close(self):
        if self._nvml_available and pynvml:
            try:
                pynvml.nvmlShutdown()
            except Exception:
                pass
            self._nvml_available = False
