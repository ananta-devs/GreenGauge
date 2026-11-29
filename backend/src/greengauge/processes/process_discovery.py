"""Process discovery and enumeration with safe access handling."""

import os
import psutil
from typing import Dict, Any, List, Optional, Tuple
from pydantic import BaseModel


class ProcessSummary(BaseModel):
    pid: int
    ppid: int
    create_time: float
    name: str
    exe: Optional[str] = None
    cpu_percent: float = 0.0
    memory_rss_bytes: int = 0
    memory_rss_mb: float = 0.0
    status: str = "running"
    is_accessible: bool = True


class ProcessDiscovery:
    """Discovers and enumerates user processes safely on Windows/Linux."""

    @classmethod
    def get_process_identity(cls, proc: psutil.Process) -> Tuple[int, float]:
        """Returns unique (PID, create_time) identity tuple."""
        return proc.pid, proc.create_time()

    @classmethod
    def list_processes(cls, filter_system: bool = True) -> List[ProcessSummary]:
        """Lists active processes with resilience against AccessDenied and NoSuchProcess."""
        results: List[ProcessSummary] = []
        for p in psutil.process_iter(
            attrs=["pid", "ppid", "name", "create_time", "status"]
        ):
            try:
                info = p.info
                pid = info["pid"]
                if filter_system and pid in (0, 4):  # System Idle, System
                    continue

                name = info.get("name") or "unknown"
                ppid = info.get("ppid") or 0
                create_time = info.get("create_time") or 0.0
                status = info.get("status") or "running"

                exe = None
                rss_bytes = 0
                cpu_pct = 0.0
                try:
                    exe = p.exe()
                except (psutil.AccessDenied, psutil.NoSuchProcess):
                    pass

                try:
                    mem_info = p.memory_info()
                    rss_bytes = mem_info.rss
                except (psutil.AccessDenied, psutil.NoSuchProcess):
                    pass

                try:
                    cpu_pct = p.cpu_percent(interval=None)
                except (psutil.AccessDenied, psutil.NoSuchProcess):
                    pass

                results.append(
                    ProcessSummary(
                        pid=pid,
                        ppid=ppid,
                        create_time=create_time,
                        name=name,
                        exe=exe,
                        cpu_percent=cpu_pct,
                        memory_rss_bytes=rss_bytes,
                        memory_rss_mb=round(rss_bytes / (1024 ** 2), 2),
                        status=status,
                        is_accessible=exe is not None or rss_bytes > 0,
                    )
                )
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue

        return results

    @classmethod
    def get_process_by_pid(cls, pid: int) -> Optional[ProcessSummary]:
        try:
            p = psutil.Process(pid)
            create_time = p.create_time()
            name = p.name()
            ppid = p.ppid()
            status = p.status()
            exe = None
            try:
                exe = p.exe()
            except (psutil.AccessDenied, psutil.NoSuchProcess):
                pass
            rss_bytes = 0
            try:
                rss_bytes = p.memory_info().rss
            except (psutil.AccessDenied, psutil.NoSuchProcess):
                pass

            return ProcessSummary(
                pid=pid,
                ppid=ppid,
                create_time=create_time,
                name=name,
                exe=exe,
                cpu_percent=p.cpu_percent(interval=None),
                memory_rss_bytes=rss_bytes,
                memory_rss_mb=round(rss_bytes / (1024 ** 2), 2),
                status=status,
                is_accessible=True,
            )
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            return None
