export type TaskCategory =
  | 'Coding'
  | 'Compiling'
  | 'Testing'
  | 'Machine Learning'
  | 'Data Processing'
  | 'Image Processing'
  | 'Audio Processing'
  | 'Video Processing'
  | 'General Computing'
  | 'Other'

export interface Task {
  id: string
  name: string
  category: TaskCategory | string
  description?: string | null
  project_name?: string | null
  created_at: string
}

export interface TaskCreate {
  name: string
  category: TaskCategory | string
  description?: string
  project_name?: string
}

export interface ProcessInfo {
  pid: number
  ppid: number
  name: string
  exe_path?: string | null
  cpu_percent: number
  rss_mb: number
  create_time?: number | null
  status: string
}

export interface StartSessionPayload {
  root_pids: number[]
  include_children: boolean
  measurement_engine: 'codecarbon' | 'eco2ai'
  tracking_mode?: string
  measurement_interval_sec?: number
  carbon_region?: string
}

export interface LiveSessionStatus {
  session_id: string | null
  task_id?: string | null
  task_name?: string | null
  status: 'idle' | 'running' | 'completed' | 'not_active'
  elapsed_seconds?: number
  active_process_count?: number
  total_member_count?: number
  task_cpu_share?: number
  task_rss_mb?: number
  latest_energy_kwh?: number | null
  latest_co2e_g?: number | null
  measurement_engine?: string
  carbon_region?: string
}

export interface SessionSummary {
  id: string
  task_id: string
  task_name?: string | null
  status: string
  measurement_engine: string
  tracking_mode: string
  started_at?: string | null
  stopped_at?: string | null
  duration_seconds?: number | null
}

export interface ComponentAttributionOut {
  component: string
  epistemic_class: string
  completeness_status: string
  raw_source_energy_kwh?: number | null
  raw_source_energy_joules?: number | null
  task_allocated_energy_kwh?: number | null
  task_allocated_energy_joules?: number | null
  task_co2e_g?: number | null
  attribution_share_ratio?: number | null
  allocation_method: string
  is_included_in_task_total: boolean
  uncertainty_description: string
  notes?: string | null
}

export interface AttributionOut {
  completeness: string
  duration_seconds: number
  task_cpu_time_sec: number
  host_cpu_time_sec: number
  cpu_attribution_ratio: number
  total_attributed_energy_kwh: number
  total_attributed_energy_joules: number
  total_attributed_co2e_g: number
  total_attributed_co2e_kg: number
  carbon_intensity_g_kwh: number
  carbon_region: string
  engine_name: string
  warnings: string[]
  components: Record<string, ComponentAttributionOut>
}

export interface ProcessReportEntry {
  pid: number
  ppid: number
  name: string
  is_root: boolean
  status: string
  total_cpu_sec: number
  peak_rss_mb: number
}

export interface SessionReport {
  session_id: string
  task_id: string
  task_name: string
  category: string
  description?: string | null
  measurement_engine: string
  tracking_mode: string
  duration_seconds: number
  started_at?: string | null
  stopped_at?: string | null
  attribution?: AttributionOut | null
  tracked_processes: ProcessReportEntry[]
  hardware?: Record<string, any> | null
  carbon_intensity_info?: Record<string, any> | null
  raw_engine?: Record<string, any> | null
}

export interface CPUProfile {
  model: string
  manufacturer: string
  physical_cores: number
  logical_cores: number
  architecture: string
  max_frequency_mhz?: number | null
  tdp_watts?: number | null
}

export interface RAMProfile {
  total_bytes: number
  total_gb: number
  available_gb: number
}

export interface GPUInfo {
  device_id: number
  name: string
  manufacturer: string
  total_memory_mb: number
  is_dedicated: boolean
  driver_version?: string | null
}

export interface EnergyInterfaceProfile {
  windows_emi_available: boolean
  intel_rapl_available: boolean
  nvidia_nvml_available: boolean
  ram_power_model_available: boolean
  notes: string[]
}

export interface HardwareProfile {
  operating_system: string
  os_release: string
  python_version: string
  codecarbon_version?: string | null
  eco2ai_version?: string | null
  cpu: CPUProfile
  ram: RAMProfile
  gpus: GPUInfo[]
  has_dedicated_gpu: boolean
  energy_interfaces: EnergyInterfaceProfile
}

export interface AnalyticsSummary {
  total_sessions: number
  completed_sessions: number
  total_attributed_energy_kwh: number
  total_attributed_co2e_g: number
  avg_session_duration_seconds: number
  sessions_by_category: Record<string, number>
  sessions_by_engine: Record<string, number>
  green_score?: number | null
}

export interface CompareEntry {
  session_id: string
  task_name: string
  category: string
  duration_seconds: number
  attributed_energy_kwh: number
  attributed_co2e_g: number
  cpu_share: number
  measurement_engine: string
  carbon_region: string
}

export interface CompareResponse {
  sessions: CompareEntry[]
  recommendation?: string | null
}
