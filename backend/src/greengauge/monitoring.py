"""Hardware detection and system profiling for GreenGauge."""

import os
import platform
import psutil
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field

try:
    import cpuinfo
except ImportError:
    cpuinfo = None

import warnings
with warnings.catch_warnings():
    warnings.simplefilter("ignore", category=FutureWarning)
    try:
        import pynvml
    except (ImportError, Exception):
        pynvml = None


class CPUProfile(BaseModel):
    model: str
    manufacturer: str = "Unknown"
    physical_cores: int
    logical_cores: int
    architecture: str
    max_frequency_mhz: Optional[float] = None
    tdp_watts: Optional[float] = None


class RAMProfile(BaseModel):
    total_bytes: int
    total_gb: float
    available_gb: float


class GPUInfo(BaseModel):
    device_id: int
    name: str
    manufacturer: str = "Unknown"
    total_memory_mb: float
    is_dedicated: bool
    driver_version: Optional[str] = None


class EnergyInterfaceProfile(BaseModel):
    windows_emi_available: bool = False
    intel_rapl_available: bool = False
    nvidia_nvml_available: bool = False
    ram_power_model_available: bool = True
    notes: List[str] = Field(default_factory=list)


class HardwareProfile(BaseModel):
    operating_system: str
    os_release: str
    python_version: str
    codecarbon_version: Optional[str] = None
    eco2ai_version: Optional[str] = None
    cpu: CPUProfile
    ram: RAMProfile
    gpus: List[GPUInfo] = Field(default_factory=list)
    has_dedicated_gpu: bool = False
    energy_interfaces: EnergyInterfaceProfile


class HardwareDetector:
    """Detects workstation hardware, system topology, and power measurement interfaces."""

    @classmethod
    def detect_cpu(cls) -> CPUProfile:
        model = platform.processor() or "Unknown CPU"
        architecture = platform.machine()
        physical_cores = psutil.cpu_count(logical=False) or psutil.cpu_count(logical=True) or 1
        logical_cores = psutil.cpu_count(logical=True) or 1

        freq = psutil.cpu_freq()
        max_freq = freq.max if freq else None

        # Enhanced info via py-cpuinfo if present
        if cpuinfo:
            try:
                info = cpuinfo.get_cpu_info()
                model = info.get("brand_raw", model)
                architecture = info.get("arch", architecture)
            except Exception:
                pass

        # Reference TDP estimation for known baseline architectures
        tdp = None
        if "i5-1235U" in model or "1235U" in model:
            tdp = 15.0

        manufacturer = "Intel" if "Intel" in model or "GenuineIntel" in model else ("AMD" if "AMD" in model else "Unknown")
        if cpuinfo:
            try:
                info = cpuinfo.get_cpu_info()
                vendor = info.get("vendor_id_raw", "")
                if "Intel" in vendor:
                    manufacturer = "Intel"
                elif "AMD" in vendor:
                    manufacturer = "AMD"
            except Exception:
                pass

        return CPUProfile(
            model=model,
            manufacturer=manufacturer,
            physical_cores=physical_cores,
            logical_cores=logical_cores,
            architecture=architecture,
            max_frequency_mhz=max_freq,
            tdp_watts=tdp,
        )

    @classmethod
    def detect_ram(cls) -> RAMProfile:
        vmem = psutil.virtual_memory()
        total_gb = round(vmem.total / (1024 ** 3), 3)
        available_gb = round(vmem.available / (1024 ** 3), 3)
        return RAMProfile(
            total_bytes=vmem.total,
            total_gb=total_gb,
            available_gb=available_gb,
        )

    @classmethod
    def detect_gpus(cls) -> List[GPUInfo]:
        gpus: List[GPUInfo] = []
        if pynvml:
            try:
                pynvml.nvmlInit()
                device_count = pynvml.nvmlDeviceGetCount()
                driver_ver = pynvml.nvmlSystemGetDriverVersion()
                for i in range(device_count):
                    handle = pynvml.nvmlDeviceGetHandleByIndex(i)
                    name = pynvml.nvmlDeviceGetName(handle)
                    if isinstance(name, bytes):
                        name = name.decode("utf-8")
                    mem = pynvml.nvmlDeviceGetMemoryInfo(handle)
                    gpus.append(
                        GPUInfo(
                            device_id=i,
                            name=name,
                            manufacturer="NVIDIA",
                            total_memory_mb=round(mem.total / (1024 ** 2), 2),
                            is_dedicated=True,
                            driver_version=driver_ver,
                        )
                    )
                pynvml.nvmlShutdown()
            except Exception:
                pass

        # If no discrete GPU detected, probe Windows system for integrated graphics
        if not gpus and platform.system() == "Windows":
            try:
                import subprocess
                import json
                cmd = [
                    "powershell",
                    "-NoProfile",
                    "-Command",
                    "Get-CimInstance Win32_VideoController | Select-Object Name, AdapterRAM, DriverVersion | ConvertTo-Json",
                ]
                proc = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
                if proc.returncode == 0 and proc.stdout.strip():
                    data = json.loads(proc.stdout)
                    if isinstance(data, dict):
                        data = [data]
                    for idx, item in enumerate(data):
                        name = str(item.get("Name") or "Unknown Integrated GPU")
                        ram_bytes = item.get("AdapterRAM") or 0
                        ram_mb = round(float(ram_bytes) / (1024 ** 2), 2) if ram_bytes else 0.0
                        driver = str(item.get("DriverVersion") or "")
                        mfg = "Intel" if "Intel" in name else ("AMD" if "AMD" in name or "Radeon" in name else "Unknown")
                        gpus.append(
                            GPUInfo(
                                device_id=idx,
                                name=name,
                                manufacturer=mfg,
                                total_memory_mb=ram_mb,
                                is_dedicated=False,
                                driver_version=driver if driver else None,
                            )
                        )
            except Exception:
                pass

        return gpus

    @classmethod
    def detect_energy_interfaces(cls, gpus: List[GPUInfo]) -> EnergyInterfaceProfile:
        notes = []
        # On Windows, CodeCarbon checks Windows Energy Meter Interface (Windows EMI)
        is_windows = platform.system() == "Windows"
        windows_emi = is_windows  # On Windows 11 CodeCarbon supports Windows EMI
        rapl_direct = False

        if is_windows:
            notes.append("Windows OS detected: Direct MSR RAPL blocked by HVCI; Windows EMI utilized.")

        has_discrete = any(g.is_dedicated for g in gpus)
        if not has_discrete:
            notes.append("No discrete NVIDIA GPU detected. Integrated graphics power is subsumed under package CPU.")

        notes.append("RAM power estimated via capacity model (~0.375 W/GB or 10W standard).")

        return EnergyInterfaceProfile(
            windows_emi_available=windows_emi,
            intel_rapl_available=rapl_direct,
            nvidia_nvml_available=has_discrete,
            ram_power_model_available=True,
            notes=notes,
        )

    @classmethod
    def get_hardware_profile(cls) -> HardwareProfile:
        cpu = cls.detect_cpu()
        ram = cls.detect_ram()
        gpus = cls.detect_gpus()
        energy_interfaces = cls.detect_energy_interfaces(gpus)
        has_dedicated = any(g.is_dedicated for g in gpus)

        # Detect CodeCarbon version
        cc_version = None
        try:
            import codecarbon
            cc_version = getattr(codecarbon, "__version__", None)
        except Exception:
            pass

        # Detect eco2AI version
        eco_version = None
        try:
            import eco2ai
            eco_version = getattr(eco2ai, "__version__", None)
        except Exception:
            pass

        return HardwareProfile(
            operating_system=platform.system(),
            os_release=platform.version(),
            python_version=platform.python_version(),
            codecarbon_version=cc_version,
            eco2ai_version=eco_version,
            cpu=cpu,
            ram=ram,
            gpus=gpus,
            has_dedicated_gpu=has_dedicated,
            energy_interfaces=energy_interfaces,
        )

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
