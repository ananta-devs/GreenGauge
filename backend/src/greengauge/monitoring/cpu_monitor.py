"""CPU resource monitoring and delta calculation."""

import time
import psutil
from typing import Dict, Any, Optional
from pydantic import BaseModel


class HostCPUSnapshot(BaseModel):
    timestamp: float
    user_sec: float
    system_sec: float
    idle_sec: float
    total_active_sec: float
    cpu_percent: float


class CPUMonitor:
    """Monitors system-wide CPU active and idle times."""

    def __init__(self):
        self._last_snapshot: Optional[HostCPUSnapshot] = None

    def sample(self) -> HostCPUSnapshot:
        times = psutil.cpu_times()
        percent = psutil.cpu_percent(interval=None)
        user = times.user
        system = times.system
        idle = times.idle
        active = user + system
        snapshot = HostCPUSnapshot(
            timestamp=time.time(),
            user_sec=user,
            system_sec=system,
            idle_sec=idle,
            total_active_sec=active,
            cpu_percent=percent,
        )
        self._last_snapshot = snapshot
        return snapshot

    @classmethod
    def calculate_delta_active(
        cls, start_snap: HostCPUSnapshot, end_snap: HostCPUSnapshot
    ) -> float:
        """Returns host-wide active CPU time in seconds between two snapshots."""
        delta = end_snap.total_active_sec - start_snap.total_active_sec
        return max(0.0, delta)
