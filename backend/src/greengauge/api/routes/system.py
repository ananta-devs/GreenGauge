"""FastAPI route: health, hardware, processes."""

from __future__ import annotations
import psutil
from typing import List, Optional
from fastapi import APIRouter, HTTPException

from ...monitoring.hardware_detector import HardwareDetector
from ...api.schemas.schemas import ProcessInfo

router = APIRouter()


@router.get("/health")
def health_check():
    return {"status": "ok", "service": "GreenGauge", "version": "0.2.0"}


@router.get("/hardware")
def get_hardware():
    profile = HardwareDetector.get_hardware_profile()
    return profile.model_dump()


@router.get("/processes", response_model=List[ProcessInfo])
def list_processes(search: Optional[str] = None):
    """List running processes visible to the current user."""
    results: List[ProcessInfo] = []
    for proc in psutil.process_iter(["pid", "ppid", "name", "exe", "cpu_percent", "memory_info", "create_time", "status"]):
        try:
            info = proc.info
            name = info.get("name") or ""
            if search and search.lower() not in name.lower():
                continue
            rss = info.get("memory_info")
            rss_mb = round(rss.rss / (1024 ** 2), 2) if rss else 0.0
            results.append(ProcessInfo(
                pid=info["pid"],
                ppid=info.get("ppid") or 0,
                name=name,
                exe_path=info.get("exe"),
                cpu_percent=round(info.get("cpu_percent") or 0.0, 2),
                rss_mb=rss_mb,
                create_time=info.get("create_time"),
                status=info.get("status") or "running",
            ))
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return results


@router.get("/processes/{pid}", response_model=ProcessInfo)
def get_process(pid: int):
    try:
        proc = psutil.Process(pid)
        rss_mb = 0.0
        try:
            rss_mb = round(proc.memory_info().rss / (1024 ** 2), 2)
        except psutil.AccessDenied:
            pass
        return ProcessInfo(
            pid=proc.pid,
            ppid=proc.ppid(),
            name=proc.name(),
            exe_path=proc.exe() if hasattr(proc, "exe") else None,
            cpu_percent=proc.cpu_percent(interval=0.1),
            rss_mb=rss_mb,
            create_time=proc.create_time(),
            status=proc.status(),
        )
    except psutil.NoSuchProcess:
        raise HTTPException(status_code=404, detail=f"Process {pid} not found.")
    except psutil.AccessDenied:
        raise HTTPException(status_code=403, detail=f"Access denied to process {pid}.")
