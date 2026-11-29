"""Hardware detection standalone verification script."""

import json
from greengauge.monitoring.hardware_detector import HardwareDetector


def main():
    print("=" * 60)
    print("GreenGauge: Hardware & Sensor Interface Detection")
    print("=" * 60)

    profile = HardwareDetector.get_hardware_profile()

    print(f"OS: {profile.operating_system} (Version: {profile.os_release})")
    print(f"Python: {profile.python_version}")
    print(f"CodeCarbon Version: {profile.codecarbon_version or 'Not Installed'}")
    print(f"eco2AI Version: {profile.eco2ai_version or 'Not Installed'}")
    print(f"CPU Model: {profile.cpu.model} (Manufacturer: {profile.cpu.manufacturer})")
    print(f"Architecture: {profile.cpu.architecture}")
    print(f"Physical Cores: {profile.cpu.physical_cores}, Logical Cores: {profile.cpu.logical_cores}")
    if profile.cpu.max_frequency_mhz:
        print(f"Max Frequency: {profile.cpu.max_frequency_mhz:.1f} MHz")
    if profile.cpu.tdp_watts:
        print(f"TDP Baseline: {profile.cpu.tdp_watts} W")

    print(f"RAM Total: {profile.ram.total_gb:.2f} GB (Available: {profile.ram.available_gb:.2f} GB)")

    print(f"GPUs Detected: {len(profile.gpus)} (Has Dedicated: {profile.has_dedicated_gpu})")
    for g in profile.gpus:
        kind = "Dedicated" if g.is_dedicated else "Integrated"
        print(f" - [{g.device_id}] {g.name} ({g.total_memory_mb} MB) [Manufacturer: {g.manufacturer}, Type: {kind}, Driver: {g.driver_version}]")

    print("\nPower & Energy Measurement Interfaces:")
    interfaces = profile.energy_interfaces
    print(f" - Windows EMI / RAPL: {'Available' if interfaces.windows_emi_available else 'Unavailable'}")
    print(f" - Direct Intel MSR: {'Available' if interfaces.intel_rapl_available else 'Unavailable (HVCI Protected)'}")
    print(f" - NVIDIA NVML: {'Available' if interfaces.nvidia_nvml_available else 'Unavailable'}")
    print(f" - RAM Power Model: {'Available' if interfaces.ram_power_model_available else 'Unavailable'}")

    print("\nNotes:")
    for n in interfaces.notes:
        print(f" * {n}")

    print("=" * 60)


if __name__ == "__main__":
    main()
