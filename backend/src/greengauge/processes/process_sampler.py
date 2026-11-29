"""Periodic process sampling loop capturing time-series resource observations."""

import time
import threading
from typing import Dict, List, Optional
from pydantic import BaseModel, Field

from .membership_manager import TaskMembershipManager
from ..monitoring.cpu_monitor import CPUMonitor, HostCPUSnapshot
from ..monitoring.memory_monitor import MemoryMonitor, HostMemorySnapshot


class TaskIntervalObservation(BaseModel):
    timestamp: float
    elapsed_seconds: float
    task_cpu_user_sec: float
    task_cpu_sys_sec: float
    task_cpu_total_sec: float
    task_delta_cpu_sec: float
    host_delta_cpu_sec: float
    task_cpu_share: float
    task_rss_bytes: int
    task_rss_mb: float
    host_rss_bytes: int
    active_process_count: int
    total_member_count: int


class ProcessSampler:
    """
    Samples task processes and host resources at regular intervals.
    Can be run synchronously (tick()) or via a background thread.
    """

    def __init__(
        self,
        membership_manager: TaskMembershipManager,
        interval_sec: float = 1.0,
    ):
        self.membership_manager = membership_manager
        self.interval_sec = interval_sec
        self.cpu_monitor = CPUMonitor()
        self.mem_monitor = MemoryMonitor()

        self._observations: List[TaskIntervalObservation] = []
        self._start_time: Optional[float] = None
        self._last_tick_time: Optional[float] = None
        self._last_host_cpu: Optional[HostCPUSnapshot] = None
        self._last_task_total_cpu: float = 0.0

        self._running = False
        self._thread: Optional[threading.Thread] = None

    @property
    def observations(self) -> List[TaskIntervalObservation]:
        return self._observations

    def start(self):
        """Initializes baseline counters and starts sampling."""
        self._start_time = time.time()
        self._last_tick_time = self._start_time
        self.membership_manager.discover_and_update()
        self._last_host_cpu = self.cpu_monitor.sample()

        # Sum initial CPU time across all members
        initial_task_cpu = sum(
            m.total_cpu_sec for m in self.membership_manager.members.values()
        )
        self._last_task_total_cpu = initial_task_cpu
        self._running = True

    def tick(self) -> TaskIntervalObservation:
        """Executes a single sampling interval tick."""
        now = time.time()
        # 1. Update process members & discover descendants
        self.membership_manager.discover_and_update()

        # 2. Host CPU & Memory sample
        current_host_cpu = self.cpu_monitor.sample()
        current_host_mem = self.mem_monitor.sample()

        # 3. Calculate host delta active CPU seconds
        host_delta_active = 0.0
        if self._last_host_cpu:
            host_delta_active = CPUMonitor.calculate_delta_active(
                self._last_host_cpu, current_host_cpu
            )

        # 4. Calculate task CPU & memory totals (ignoring excluded members)
        task_user_sec = sum(
            max(0.0, m.accumulated_cpu_user_sec - m.baseline_cpu_user_sec)
            for m in self.membership_manager.members.values()
            if not m.is_excluded
        )
        task_sys_sec = sum(
            max(0.0, m.accumulated_cpu_sys_sec - m.baseline_cpu_sys_sec)
            for m in self.membership_manager.members.values()
            if not m.is_excluded
        )
        task_total_cpu = task_user_sec + task_sys_sec

        task_delta_cpu = max(0.0, task_total_cpu - self._last_task_total_cpu)

        # 5. Calculate task CPU share (alpha)
        cpu_share = 0.0
        if host_delta_active > 0.0:
            cpu_share = min(1.0, task_delta_cpu / host_delta_active)

        # 6. Sum current RSS across all non-exited, non-excluded members
        task_rss_bytes = sum(
            m.last_known_rss_bytes
            for m in self.membership_manager.members.values()
            if not m.has_exited and not m.is_excluded
        )

        obs = TaskIntervalObservation(
            timestamp=now,
            elapsed_seconds=round(now - (self._start_time or now), 3),
            task_cpu_user_sec=round(task_user_sec, 4),
            task_cpu_sys_sec=round(task_sys_sec, 4),
            task_cpu_total_sec=round(task_total_cpu, 4),
            task_delta_cpu_sec=round(task_delta_cpu, 4),
            host_delta_cpu_sec=round(host_delta_active, 4),
            task_cpu_share=round(cpu_share, 4),
            task_rss_bytes=task_rss_bytes,
            task_rss_mb=round(task_rss_bytes / (1024 ** 2), 2),
            host_rss_bytes=current_host_mem.used_bytes,
            active_process_count=self.membership_manager.active_members_count,
            total_member_count=self.membership_manager.total_members_count,
        )

        self._observations.append(obs)
        self._last_tick_time = now
        self._last_host_cpu = current_host_cpu
        self._last_task_total_cpu = task_total_cpu
        return obs

    def start_background(self):
        """Starts background sampling loop thread."""
        self.start()
        self._thread = threading.Thread(target=self._run_loop, daemon=True)
        self._thread.start()

    def _run_loop(self):
        while self._running:
            time.sleep(self.interval_sec)
            if self._running:
                try:
                    self.tick()
                except Exception:
                    pass

    def stop(self):
        """Stops background sampling and executes a final observation tick."""
        if not self._running:
            return
        self._running = False
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=2.0)
        # Final tick
        try:
            self.tick()
        except Exception:
            pass
