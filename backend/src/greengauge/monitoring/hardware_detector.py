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

        return CPUProfile(
            model=model,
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
                            total_memory_mb=round(mem.total / (1024 ** 2), 2),
                            is_dedicated=True,
                            driver_version=driver_ver,
                        )
                    )
                pynvml.nvmlShutdown()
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

        nvml_avail = len(gpus) > 0
        if not nvml_avail:
            notes.append("No discrete NVIDIA GPU detected. Integrated graphics power is subsumed under package CPU.")

        notes.append("RAM power estimated via capacity model (~0.375 W/GB or 10W standard).")

        return EnergyInterfaceProfile(
            windows_emi_available=windows_emi,
            intel_rapl_available=rapl_direct,
            nvidia_nvml_available=nvml_avail,
            ram_power_model_available=True,
            notes=notes,
        )

    @classmethod
    def get_hardware_profile(cls) -> HardwareProfile:
        cpu = cls.detect_cpu()
        ram = cls.detect_ram()
        gpus = cls.detect_gpus()
        energy_interfaces = cls.detect_energy_interfaces(gpus)

        return HardwareProfile(
            operating_system=platform.system(),
            os_release=platform.version(),
            python_version=platform.python_version(),
            cpu=cpu,
            ram=ram,
            gpus=gpus,
            has_dedicated_gpu=len(gpus) > 0,
            energy_interfaces=energy_interfaces,
        )
