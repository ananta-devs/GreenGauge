import React, { useEffect, useState } from 'react'
import {
  FileText,
  Download,
  Zap,
  Leaf,
  Cpu,
  Layers,
  ShieldAlert,
  CheckCircle2,
  AlertTriangle,
  ArrowLeft,
  Info,
} from 'lucide-react'
import { api } from '../services/api'
import type { SessionReport } from '../types'

interface ReportPageProps {
  sessionId: string
  onBack: () => void
}

export const ReportPage: React.FC<ReportPageProps> = ({ sessionId, onBack }) => {
  const [report, setReport] = useState<SessionReport | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    const fetchReport = async () => {
      try {
        setLoading(true)
        const data = await api.getSessionReport(sessionId)
        setReport(data)
      } catch (err: any) {
        setError(err.message)
      } finally {
        setLoading(false)
      }
    }
    fetchReport()
  }, [sessionId])

  const getEpistemicBadge = (cls: string) => {
    switch (cls) {
      case 'DIRECT_MEASUREMENT':
        return <span className="px-2 py-0.5 rounded text-[10px] font-semibold bg-emerald-500/20 text-emerald-400 border border-emerald-500/30">Direct Measurement</span>
      case 'LIBRARY_ESTIMATE':
        return <span className="px-2 py-0.5 rounded text-[10px] font-semibold bg-cyan-500/20 text-cyan-400 border border-cyan-500/30">Library Model Estimate</span>
      case 'ATTRIBUTED_TASK_ESTIMATE':
        return <span className="px-2 py-0.5 rounded text-[10px] font-semibold bg-indigo-500/20 text-indigo-400 border border-indigo-500/30">Attributed Task Estimate</span>
      case 'CONTEXT_ONLY':
        return <span className="px-2 py-0.5 rounded text-[10px] font-semibold bg-amber-500/20 text-amber-400 border border-amber-500/30">Host Context Only</span>
      case 'UNSUPPORTED':
      default:
        return <span className="px-2 py-0.5 rounded text-[10px] font-semibold bg-slate-800 text-slate-400 border border-slate-700">Unsupported On Host</span>
    }
  }

  const getCompletenessBadge = (status?: string) => {
    switch (status) {
      case 'COMPLETE':
        return (
          <span className="flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">
            <CheckCircle2 className="w-3.5 h-3.5" />
            <span>Complete Attribution</span>
          </span>
        )
      case 'PARTIAL_CPU_ONLY':
        return (
          <span className="flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold bg-amber-500/20 text-amber-300 border border-amber-500/30">
            <AlertTriangle className="w-3.5 h-3.5" />
            <span>Partial (CPU Only)</span>
          </span>
        )
      case 'ESTIMATED_MODEL':
        return (
          <span className="flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold bg-cyan-500/20 text-cyan-300 border border-cyan-500/30">
            <Info className="w-3.5 h-3.5" />
            <span>Analytical Model</span>
          </span>
        )
      default:
        return (
          <span className="flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold bg-slate-800 text-slate-400">
            <span>Unavailable</span>
          </span>
        )
    }
  }

  if (loading) {
    return (
      <div className="p-12 text-center text-slate-400 text-sm">
        <div className="w-8 h-8 border-2 border-emerald-500 border-t-transparent rounded-full animate-spin mx-auto mb-3"></div>
        <p>Loading session telemetry report...</p>
      </div>
    )
  }

  if (error || !report) {
    return (
      <div className="p-6 rounded-xl bg-slate-900 border border-slate-800 space-y-4">
        <div className="text-rose-400 flex items-center gap-2">
          <ShieldAlert className="w-5 h-5" />
          <span className="font-semibold">Failed to load report</span>
        </div>
        <p className="text-xs text-slate-400">{error || 'Session not found.'}</p>
        <button
          onClick={onBack}
          className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Go Back</span>
        </button>
      </div>
    )
  }

  const attr = report.attribution

  return (
    <div className="space-y-6">
      {/* Top Header & Export Buttons */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-4 border-b border-slate-800">
        <div>
          <button
            onClick={onBack}
            className="flex items-center gap-1.5 text-xs text-slate-400 hover:text-white transition mb-2 cursor-pointer"
          >
            <ArrowLeft className="w-3.5 h-3.5" />
            <span>Back to Sessions</span>
          </button>
          <div className="flex items-center gap-3">
            <h1 className="text-xl font-bold text-white tracking-tight">{report.task_name}</h1>
            <span className="px-2 py-0.5 rounded text-xs font-semibold bg-emerald-500/15 text-emerald-400 border border-emerald-500/30">
              {report.category}
            </span>
            {getCompletenessBadge(attr?.completeness)}
          </div>
          <p className="text-xs text-slate-500 font-mono mt-1">
            Session: {report.session_id} | Engine: {report.measurement_engine.toUpperCase()} | Duration: {report.duration_seconds.toFixed(2)}s
          </p>
        </div>

        {/* Download Buttons */}
        <div className="flex items-center gap-2">
          <a
            href={api.getExportUrl(report.session_id, 'json')}
            download
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-medium transition cursor-pointer"
          >
            <Download className="w-3.5 h-3.5" />
            <span>JSON</span>
          </a>
          <a
            href={api.getExportUrl(report.session_id, 'csv')}
            download
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-medium transition cursor-pointer"
          >
            <Download className="w-3.5 h-3.5" />
            <span>CSV</span>
          </a>
          <a
            href={api.getExportUrl(report.session_id, 'markdown')}
            download
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-medium transition cursor-pointer"
          >
            <FileText className="w-3.5 h-3.5" />
            <span>Markdown</span>
          </a>
        </div>
      </div>

      {/* Main KPI Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* Attributed Energy */}
        <div className="p-5 rounded-xl bg-slate-900/50 border border-slate-800">
          <div className="flex items-center justify-between text-xs text-slate-400">
            <span>TASK ATTRIBUTED ENERGY</span>
            <Zap className="w-4 h-4 text-emerald-400" />
          </div>
          <div className="mt-3">
            <span className="text-2xl font-bold font-mono text-white">
              {attr ? (attr.total_attributed_energy_kwh * 1000).toFixed(4) : '0.0000'}
            </span>
            <span className="text-xs text-slate-400 ml-1 font-sans">mWh</span>
          </div>
          <p className="text-[11px] text-slate-500 mt-2 font-mono">
            {attr ? attr.total_attributed_energy_joules.toFixed(2) : 0} Joules
          </p>
        </div>

        {/* Attributed CO2e */}
        <div className="p-5 rounded-xl bg-slate-900/50 border border-slate-800">
          <div className="flex items-center justify-between text-xs text-slate-400">
            <span>ESTIMATED CO₂e</span>
            <Leaf className="w-4 h-4 text-teal-400" />
          </div>
          <div className="mt-3">
            <span className="text-2xl font-bold font-mono text-emerald-400">
              {attr ? (attr.total_attributed_co2e_g * 1000).toFixed(3) : '0.000'}
            </span>
            <span className="text-xs text-slate-400 ml-1 font-sans">mg CO₂e</span>
          </div>
          <p className="text-[11px] text-slate-500 mt-2">
            Factor: {attr?.carbon_intensity_g_kwh} g/kWh ({attr?.carbon_region})
          </p>
        </div>

        {/* CPU Attribution Ratio */}
        <div className="p-5 rounded-xl bg-slate-900/50 border border-slate-800">
          <div className="flex items-center justify-between text-xs text-slate-400">
            <span>CPU TIME SHARE</span>
            <Cpu className="w-4 h-4 text-indigo-400" />
          </div>
          <div className="mt-3">
            <span className="text-2xl font-bold font-mono text-white">
              {attr ? (attr.cpu_attribution_ratio * 100).toFixed(2) : '0.00'}%
            </span>
          </div>
          <p className="text-[11px] text-slate-500 mt-2 font-mono">
            {attr?.task_cpu_time_sec.toFixed(2)}s / {attr?.host_cpu_time_sec.toFixed(2)}s total
          </p>
        </div>

        {/* Tracked Processes */}
        <div className="p-5 rounded-xl bg-slate-900/50 border border-slate-800">
          <div className="flex items-center justify-between text-xs text-slate-400">
            <span>TRACKED PROCESSES</span>
            <Layers className="w-4 h-4 text-amber-400" />
          </div>
          <div className="mt-3">
            <span className="text-2xl font-bold font-mono text-white">
              {report.tracked_processes.length}
            </span>
            <span className="text-xs text-slate-400 ml-1 font-sans">processes</span>
          </div>
          <p className="text-[11px] text-slate-500 mt-2">
            Roots + discovered child branches
          </p>
        </div>
      </div>

      {/* Component Breakdown with Epistemic Badges */}
      <div className="p-5 rounded-xl bg-slate-900/50 border border-slate-800 space-y-4">
        <h3 className="text-sm font-bold text-white flex items-center gap-2">
          <span>Component-Level Energy Allocation & Epistemic Classification</span>
        </h3>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {/* CPU Component */}
          {attr?.components['cpu'] && (
            <div className="p-4 rounded-lg bg-slate-950 border border-slate-800 space-y-2.5">
              <div className="flex items-center justify-between">
                <span className="font-semibold text-white text-xs">CPU Energy</span>
                {getEpistemicBadge(attr.components['cpu'].epistemic_class)}
              </div>
              <div className="text-lg font-bold font-mono text-white">
                {attr.components['cpu'].task_allocated_energy_kwh
                  ? (attr.components['cpu'].task_allocated_energy_kwh * 1000).toFixed(4)
                  : '0.0000'}{' '}
                <span className="text-xs text-slate-400 font-sans">mWh</span>
              </div>
              <div className="text-[11px] text-slate-400 space-y-1">
                <p>Allocation: <strong className="text-slate-300">{attr.components['cpu'].allocation_method}</strong></p>
                <p className="text-slate-500">{attr.components['cpu'].uncertainty_description}</p>
              </div>
            </div>
          )}

          {/* RAM Component */}
          {attr?.components['ram'] && (
            <div className="p-4 rounded-lg bg-slate-950 border border-slate-800 space-y-2.5">
              <div className="flex items-center justify-between">
                <span className="font-semibold text-white text-xs">RAM Energy</span>
                {getEpistemicBadge(attr.components['ram'].epistemic_class)}
              </div>
              <div className="text-lg font-bold font-mono text-white">
                {attr.components['ram'].task_allocated_energy_kwh
                  ? (attr.components['ram'].task_allocated_energy_kwh * 1000).toFixed(4)
                  : '0.0000'}{' '}
                <span className="text-xs text-slate-400 font-sans">mWh</span>
              </div>
              <div className="text-[11px] text-slate-400 space-y-1">
                <p>Allocation: <strong className="text-slate-300">{attr.components['ram'].allocation_method}</strong></p>
                <p className="text-slate-500">{attr.components['ram'].uncertainty_description}</p>
              </div>
            </div>
          )}

          {/* GPU Component */}
          {attr?.components['gpu'] && (
            <div className="p-4 rounded-lg bg-slate-950 border border-slate-800 space-y-2.5">
              <div className="flex items-center justify-between">
                <span className="font-semibold text-white text-xs">GPU Energy</span>
                {getEpistemicBadge(attr.components['gpu'].epistemic_class)}
              </div>
              <div className="text-lg font-bold font-mono text-slate-400">
                {attr.components['gpu'].task_allocated_energy_kwh != null
                  ? `${(attr.components['gpu'].task_allocated_energy_kwh * 1000).toFixed(4)} mWh`
                  : 'Unsupported / Unallocated'}
              </div>
              <div className="text-[11px] text-slate-400 space-y-1">
                <p>Status: <strong className="text-amber-400">{attr.components['gpu'].notes || 'Integrated Graphics'}</strong></p>
                <p className="text-slate-500">{attr.components['gpu'].uncertainty_description}</p>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Tracked Process Table */}
      <div className="p-5 rounded-xl bg-slate-900/50 border border-slate-800 space-y-3">
        <h3 className="text-sm font-bold text-white">Tracked Process Group Statistics</h3>
        <div className="overflow-x-auto border border-slate-800 rounded-lg bg-slate-950">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-900 border-b border-slate-800 text-slate-400 text-[11px]">
              <tr>
                <th className="py-2.5 px-3">PID</th>
                <th className="py-2.5 px-3">Process Name</th>
                <th className="py-2.5 px-3">Role</th>
                <th className="py-2.5 px-3">Total CPU Time</th>
                <th className="py-2.5 px-3">Peak RAM (MB)</th>
                <th className="py-2.5 px-3">Lifecycle</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 font-mono">
              {report.tracked_processes.map((p) => (
                <tr key={p.pid} className="hover:bg-slate-800/30 transition">
                  <td className="py-2.5 px-3 text-slate-400">{p.pid}</td>
                  <td className="py-2.5 px-3 font-sans font-medium text-slate-200">{p.name}</td>
                  <td className="py-2.5 px-3 font-sans">
                    {p.is_root ? (
                      <span className="px-1.5 py-0.5 rounded text-[10px] bg-emerald-500/20 text-emerald-400 font-semibold border border-emerald-500/30">
                        Root Target
                      </span>
                    ) : (
                      <span className="px-1.5 py-0.5 rounded text-[10px] bg-slate-800 text-slate-400">
                        Child Descendant
                      </span>
                    )}
                  </td>
                  <td className="py-2.5 px-3 text-slate-300">{p.total_cpu_sec.toFixed(3)}s</td>
                  <td className="py-2.5 px-3 text-slate-300">{p.peak_rss_mb.toFixed(1)} MB</td>
                  <td className="py-2.5 px-3 font-sans">
                    <span className={`px-1.5 py-0.5 rounded text-[10px] font-semibold ${
                      p.status === 'tracked' ? 'text-emerald-400 bg-emerald-950/40' : 'text-slate-400 bg-slate-800'
                    }`}>
                      {p.status}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Warnings & Transparency Notice */}
      {attr?.warnings && attr.warnings.length > 0 && (
        <div className="p-4 rounded-xl bg-amber-950/30 border border-amber-800/40 text-amber-300 text-xs space-y-2">
          <div className="flex items-center gap-2 font-semibold">
            <AlertTriangle className="w-4 h-4 text-amber-400" />
            <span>Measurement Transparency Disclosures</span>
          </div>
          <ul className="list-disc list-inside space-y-1 text-slate-400 text-[11px]">
            {attr.warnings.map((w, i) => (
              <li key={i}>{w}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  )
}
