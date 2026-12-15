"""Session reporting service generating structured telemetry summaries."""

import json
from pathlib import Path
from typing import Dict, Any, List, Optional
from pydantic import BaseModel

from .attribution import AttributionSummary
from .monitoring import HardwareProfile, HardwareDetector
from .processes.membership_manager import MemberProcessRecord
from .measurement.base_adapter import RawEngineResult


class ProcessTelemetryReport(BaseModel):
    pid: int
    ppid: int
    name: str
    is_root: bool
    status: str
    total_cpu_sec: float
    peak_rss_mb: float


class FullSessionReport(BaseModel):
    session_id: str
    task_name: str
    category: str
    description: Optional[str] = None
    engine_name: str
    tracking_mode: str
    duration_seconds: float
    hardware_profile: HardwareProfile
    attribution: AttributionSummary
    tracked_processes: List[ProcessTelemetryReport]
    raw_engine_result: RawEngineResult


class ReportService:
    """Constructs comprehensive session telemetry reports."""

    @classmethod
    def generate_report(
        cls,
        session_id: str,
        task_name: str,
        category: str,
        description: Optional[str],
        engine_result: RawEngineResult,
        attribution_summary: AttributionSummary,
        members: Dict[Any, MemberProcessRecord],
        hardware_profile: Optional[HardwareProfile] = None,
    ) -> FullSessionReport:
        hw = hardware_profile or HardwareDetector.get_hardware_profile()

        proc_reports: List[ProcessTelemetryReport] = []
        for member in members.values():
            proc_reports.append(
                ProcessTelemetryReport(
                    pid=member.pid,
                    ppid=member.ppid,
                    name=member.name,
                    is_root=member.is_root,
                    status="exited" if member.has_exited else "running",
                    total_cpu_sec=round(member.total_cpu_sec, 4),
                    peak_rss_mb=round(member.peak_rss_bytes / (1024 ** 2), 2),
                )
            )

        return FullSessionReport(
            session_id=session_id,
            task_name=task_name,
            category=category,
            description=description,
            engine_name=engine_result.engine_name,
            tracking_mode=engine_result.tracking_mode,
            duration_seconds=engine_result.duration_seconds,
            hardware_profile=hw,
            attribution=attribution_summary,
            tracked_processes=proc_reports,
            raw_engine_result=engine_result,
        )

"""Export service serializing session reports to JSON, CSV, and Markdown."""

import json
import csv
from pathlib import Path
from typing import Dict, Any, Optional

from .config import REPORTS_DIR


class ExportService:
    """Exports session reports to multiple standard formats."""

    @classmethod
    def export_json(cls, report: FullSessionReport, output_path: Optional[Path] = None) -> Path:
        target = output_path or (REPORTS_DIR / f"report_{report.session_id}.json")
        target.parent.mkdir(parents=True, exist_ok=True)
        with open(target, "w", encoding="utf-8") as f:
            json.dump(report.model_dump(), f, indent=2)
        return target

    @classmethod
    def export_csv(cls, report: FullSessionReport, output_path: Optional[Path] = None) -> Path:
        target = output_path or (REPORTS_DIR / f"report_{report.session_id}.csv")
        target.parent.mkdir(parents=True, exist_ok=True)

        rows = [
            ("Metric", "Value", "Unit / Notes"),
            ("Session ID", report.session_id, ""),
            ("Task Name", report.task_name, ""),
            ("Category", report.category, ""),
            ("Measurement Engine", report.engine_name, ""),
            ("Duration", report.duration_seconds, "seconds"),
            ("Completeness", report.attribution.completeness.value, ""),
            ("CPU Model", report.hardware_profile.cpu.model, ""),
            ("Total RAM", report.hardware_profile.ram.total_gb, "GB"),
            ("Task CPU Time", report.attribution.task_cpu_time_sec, "seconds"),
            ("Host CPU Time", report.attribution.host_cpu_time_sec, "seconds"),
            ("CPU Attribution Ratio", report.attribution.cpu_attribution_ratio, "ratio"),
            ("Attributed Task Energy (kWh)", report.attribution.total_attributed_energy_kwh, "kWh"),
            ("Attributed Task Energy (Joules)", report.attribution.total_attributed_energy_joules, "Joules"),
            ("Attributed CO2e (g)", report.attribution.total_attributed_co2e_g, "gCO2e"),
            ("Attributed CO2e (kg)", report.attribution.total_attributed_co2e_kg, "kgCO2e"),
            ("Carbon Intensity", report.attribution.carbon_intensity_g_kwh, "gCO2e/kWh"),
            ("Carbon Region", report.attribution.carbon_region, ""),
        ]

        # Add process breakdown
        rows.append(("", "", ""))
        rows.append(("Tracked Process PID", "Process Name", "CPU Seconds"))
        for p in report.tracked_processes:
            rows.append((str(p.pid), p.name, f"{p.total_cpu_sec:.4f}s"))

        with open(target, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerows(rows)

        return target

    @classmethod
    def export_markdown(cls, report: FullSessionReport, output_path: Optional[Path] = None) -> Path:
        target = output_path or (REPORTS_DIR / f"report_{report.session_id}.md")
        target.parent.mkdir(parents=True, exist_ok=True)

        lines = [
            f"# GreenGauge Task Report: {report.task_name}",
            f"- **Session ID:** `{report.session_id}`",
            f"- **Category:** {report.category}",
            f"- **Duration:** {report.duration_seconds:.2f} seconds",
            f"- **Measurement Engine:** {report.engine_name} ({report.tracking_mode} mode)",
            f"- **Completeness Status:** `{report.attribution.completeness.value}`",
            "",
            "## 1. Environmental Footprint",
            f"- **Total Task Attributed Energy:** **`{report.attribution.total_attributed_energy_kwh:.6f} kWh`** ({report.attribution.total_attributed_energy_joules:.2f} J)",
            f"- **Estimated Equivalent Emissions:** **`{report.attribution.total_attributed_co2e_g:.4f} gCO₂e`** ({report.attribution.total_attributed_co2e_kg:.6f} kgCO₂e)",
            f"- **Grid Carbon Intensity:** {report.attribution.carbon_intensity_g_kwh} gCO₂e/kWh (Region: {report.attribution.carbon_region})",
            "",
            "## 2. Component Attribution Breakdown",
            "| Component | Epistemic Class | Host Source Energy | Attribution Ratio | Attributed Task Energy | Notes |",
            "|---|---|---|---|---|---|",
        ]

        for name, comp in report.attribution.components.items():
            lines.append(
                f"| {name.upper()} | `{comp.epistemic_class.value}` | {comp.raw_source_energy_kwh:.6f} kWh | {comp.allocation_ratio:.4f} | {comp.attributed_energy_kwh:.6f} kWh | {comp.notes or ''} |"
            )

        lines.extend([
            "",
            "## 3. Hardware Profile",
            f"- **CPU:** {report.hardware_profile.cpu.model} ({report.hardware_profile.cpu.physical_cores} cores, {report.hardware_profile.cpu.logical_cores} threads)",
            f"- **RAM:** {report.hardware_profile.ram.total_gb} GB Total ({report.hardware_profile.ram.available_gb} GB Available)",
            f"- **OS:** {report.hardware_profile.operating_system} {report.hardware_profile.os_release}",
            "",
            "## 4. Tracked Processes",
            "| PID | PPID | Process Name | Role | Status | CPU Time (s) | Peak RSS (MB) |",
            "|---|---|---|---|---|---|---|",
        ])

        for p in report.tracked_processes:
            role = "Root" if p.is_root else "Child"
            lines.append(
                f"| {p.pid} | {p.ppid} | `{p.name}` | {role} | {p.status} | {p.total_cpu_sec:.2f} | {p.peak_rss_mb:.1f} |"
            )

        if report.attribution.warnings:
            lines.extend([
                "",
                "## 5. Epistemic Warnings & Notes",
            ])
            for w in report.attribution.warnings:
                lines.append(f"- ⚠️ {w}")

        with open(target, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

        return target
