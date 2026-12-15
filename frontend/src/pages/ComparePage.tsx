import React, { useEffect, useState } from 'react'
import {
  GitCompare,
  Zap,
  Lightbulb,
  AlertCircle,
  ArrowLeft,
} from 'lucide-react'
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from 'recharts'
import { api } from '../services/api'
import type { CompareResponse, SessionSummary } from '../types'

interface ComparePageProps {
  initialSessionIds?: string[]
  onBackToHistory: () => void
}

export const ComparePage: React.FC<ComparePageProps> = ({
  initialSessionIds = [],
  onBackToHistory,
}) => {
  const [allSessions, setAllSessions] = useState<SessionSummary[]>([])
  const [selectedIds, setSelectedIds] = useState<string[]>(initialSessionIds)
  const [comparison, setComparison] = useState<CompareResponse | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    const fetchHistory = async () => {
      try {
        const data = await api.getSessions(0, 50)
        const completed = data.filter((s) => s.status === 'completed')
        setAllSessions(completed)
        if (initialSessionIds.length === 0 && completed.length >= 2) {
          setSelectedIds([completed[0].id, completed[1].id])
        }
      } catch (err: any) {
        setError(err.message)
      }
    }
    fetchHistory()
  }, [initialSessionIds.length])

  useEffect(() => {
    if (selectedIds.length < 2) return
    const runCompare = async () => {
      try {
        const res = await api.compareSessions(selectedIds)
        setComparison(res)
        setError(null)
      } catch (err: any) {
        setError(err.message)
      }
    }
    runCompare()
  }, [selectedIds])

  const toggleSession = (id: string) => {
    setSelectedIds((prev) =>
      prev.includes(id) ? prev.filter((i) => i !== id) : [...prev, id]
    )
  }

  const chartData = comparison
    ? comparison.sessions.map((s) => ({
        name: s.task_name,
        energy_mwh: Number((s.attributed_energy_kwh * 1000).toFixed(4)),
        co2e_mg: Number((s.attributed_co2e_g * 1000).toFixed(3)),
        duration: Number(s.duration_seconds.toFixed(1)),
      }))
    : []

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-800">
        <div>
          <button
            onClick={onBackToHistory}
            className="flex items-center gap-1.5 text-xs text-slate-400 hover:text-white transition mb-2 cursor-pointer"
          >
            <ArrowLeft className="w-3.5 h-3.5" />
            <span>Back to History</span>
          </button>
          <h1 className="text-xl font-bold text-white tracking-tight flex items-center gap-2">
            <GitCompare className="w-5 h-5 text-emerald-400" />
            <span>Workload Energy & Carbon Comparison</span>
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Compare environmental footprints across different algorithms, model sizes, or code optimizations.
          </p>
        </div>
      </div>

      {error && (
        <div className="p-3.5 rounded-lg bg-rose-950/40 border border-rose-800/50 text-rose-300 text-xs flex items-center gap-2">
          <AlertCircle className="w-4 h-4 text-rose-400" />
          <span>{error}</span>
        </div>
      )}

      {/* Session Multi-Selector */}
      <div className="p-4 rounded-xl bg-slate-900/50 border border-slate-800 space-y-3">
        <div className="flex items-center justify-between text-xs">
          <span className="font-semibold text-slate-300">
            Select Sessions to Compare (Minimum 2):
          </span>
          <span className="text-slate-500 font-mono">
            {selectedIds.length} selected
          </span>
        </div>

        <div className="flex flex-wrap gap-2 max-h-36 overflow-y-auto">
          {allSessions.map((s) => {
            const active = selectedIds.includes(s.id)
            return (
              <button
                key={s.id}
                onClick={() => toggleSession(s.id)}
                className={`px-3 py-1.5 rounded-lg text-xs font-medium border transition cursor-pointer flex items-center gap-2 ${
                  active
                    ? 'bg-emerald-500/20 border-emerald-500/40 text-emerald-300'
                    : 'bg-slate-950 border-slate-800 text-slate-400 hover:border-slate-700'
                }`}
              >
                <span>{s.task_name || 'Workload'}</span>
                <span className="text-[10px] uppercase text-slate-500 font-mono">({s.measurement_engine})</span>
              </button>
            )
          })}
        </div>
      </div>

      {/* Recommendation Card */}
      {comparison?.recommendation && (
        <div className="p-5 rounded-xl bg-gradient-to-r from-emerald-950/50 to-slate-900 border border-emerald-500/30 flex items-start gap-3.5 shadow-md">
          <div className="w-9 h-9 rounded-lg bg-emerald-500/20 border border-emerald-500/30 flex items-center justify-center shrink-0 text-emerald-400">
            <Lightbulb className="w-5 h-5" />
          </div>
          <div>
            <h4 className="text-xs font-bold uppercase tracking-wider text-emerald-400">
              Green Computing Recommendation
            </h4>
            <p className="text-sm text-slate-200 mt-1 font-medium leading-relaxed">
              {comparison.recommendation}
            </p>
          </div>
        </div>
      )}

      {/* Visual Chart */}
      {chartData.length > 0 && (
        <div className="p-5 rounded-xl bg-slate-900/50 border border-slate-800 space-y-4">
          <h3 className="text-sm font-bold text-white flex items-center gap-2">
            <Zap className="w-4 h-4 text-emerald-400" />
            <span>Comparative Task Energy & Emissions</span>
          </h3>

          <div className="h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData} margin={{ top: 20, right: 30, left: 10, bottom: 5 }}>
                <XAxis dataKey="name" stroke="#64748b" fontSize={11} tickLine={false} />
                <YAxis stroke="#64748b" fontSize={11} tickLine={false} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px' }}
                  labelStyle={{ color: '#e2e8f0', fontWeight: 'bold' }}
                />
                <Legend wrapperStyle={{ fontSize: '11px', paddingTop: '10px' }} />
                <Bar dataKey="energy_mwh" name="Energy (mWh)" fill="#10b981" radius={[4, 4, 0, 0]} />
                <Bar dataKey="co2e_mg" name="CO₂e (mg)" fill="#06b6d4" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}

      {/* Side-by-Side Comparison Table */}
      {comparison && comparison.sessions.length > 0 && (
        <div className="p-5 rounded-xl bg-slate-900/50 border border-slate-800 space-y-3">
          <h3 className="text-sm font-bold text-white">Workload Comparison Details</h3>
          <div className="overflow-x-auto border border-slate-800 rounded-lg bg-slate-950">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-900 border-b border-slate-800 text-slate-400 text-[11px]">
                <tr>
                  <th className="py-2.5 px-3">Task Name</th>
                  <th className="py-2.5 px-3">Category</th>
                  <th className="py-2.5 px-3">Engine</th>
                  <th className="py-2.5 px-3">Duration</th>
                  <th className="py-2.5 px-3">Attributed Energy</th>
                  <th className="py-2.5 px-3">Attributed CO₂e</th>
                  <th className="py-2.5 px-3">CPU Share</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60 font-mono">
                {comparison.sessions.map((s) => (
                  <tr key={s.session_id} className="hover:bg-slate-800/30 transition">
                    <td className="py-2.5 px-3 font-sans font-medium text-slate-200">
                      {s.task_name}
                    </td>
                    <td className="py-2.5 px-3 font-sans text-slate-400">{s.category}</td>
                    <td className="py-2.5 px-3 uppercase text-[10px] text-slate-400">
                      {s.measurement_engine}
                    </td>
                    <td className="py-2.5 px-3 text-slate-300">{s.duration_seconds.toFixed(2)}s</td>
                    <td className="py-2.5 px-3 text-emerald-400 font-semibold">
                      {(s.attributed_energy_kwh * 1000).toFixed(4)} mWh
                    </td>
                    <td className="py-2.5 px-3 text-teal-400 font-semibold">
                      {(s.attributed_co2e_g * 1000).toFixed(3)} mg
                    </td>
                    <td className="py-2.5 px-3 text-slate-300">
                      {(s.cpu_share * 100).toFixed(1)}%
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  )
}
