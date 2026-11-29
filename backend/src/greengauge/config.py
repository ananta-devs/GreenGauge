"""Configuration management for GreenGauge."""

from pathlib import Path
from pydantic import BaseModel, Field

# Base directories
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
BACKEND_ROOT = PROJECT_ROOT / "backend"
RESULTS_DIR = BACKEND_ROOT / "results"
RAW_RESULTS_DIR = RESULTS_DIR / "raw"
CODECARBON_DIR = RESULTS_DIR / "codecarbon"
ECO2AI_DIR = RESULTS_DIR / "eco2ai"
REPORTS_DIR = RESULTS_DIR / "reports"

for directory in [RESULTS_DIR, RAW_RESULTS_DIR, CODECARBON_DIR, ECO2AI_DIR, REPORTS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)


class GreenGaugeConfig(BaseModel):
    """Configuration settings for GreenGauge backend."""
    app_name: str = "GreenGauge"
    api_host: str = "127.0.0.1"
    api_port: int = 8000
    debug: bool = False

    # Sampling settings
    process_sample_interval_sec: float = 1.0
    measurement_sample_interval_sec: int = 1

    # Regional carbon intensity defaults
    default_carbon_intensity_g_kwh: float = 708.2  # India CEA baseline
    default_carbon_region: str = "IN"

    # Engine defaults
    default_measurement_engine: str = "codecarbon"


settings = GreenGaugeConfig()
