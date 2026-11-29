"""Memory resource monitoring."""

import time
import psutil
from typing import Dict, Any, Optional
from pydantic import BaseModel


class HostMemorySnapshot(BaseModel):
    timestamp: float
    total_bytes: int
    available_bytes: int
    used_bytes: int
    percent: float


class MemoryMonitor:
    """Monitors host memory utilization."""

    def sample(self) -> HostMemorySnapshot:
        vm = psutil.virtual_memory()
        return HostMemorySnapshot(
            timestamp=time.time(),
            total_bytes=vm.total,
            available_bytes=vm.available,
            used_bytes=vm.used,
            percent=vm.percent,
        )
