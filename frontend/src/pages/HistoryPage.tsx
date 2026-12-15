import React, { useEffect, useState } from 'react'
import {
  Search,
  Filter,
  GitCompare,
  ArrowRight,
  RefreshCw,
  AlertCircle,
} from 'lucide-react'
import { api } from '../services/api'
import type { SessionSummary } from '../types'

interface HistoryPageProps {
  onSelectSession: (sessionId: string) => void
  onNavigateToCompare: (sessionIds: string[]) => void
}

export const HistoryPage: React.FC<HistoryPageProps> = ({
  onSelectSession,
  onNavigateToCompare,
}) => {
  const [sessions, setSessions] = useState<SessionSummary[]>([])
  const [search, setSearch] = useState('')
  const [engineFilter, setEngineFilter] = useState('all')
  const [selectedIds, setSelectedIds] = useState<string[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const fetchSessions = async () => {
    try {
      setLoading(true)
      const data = await api.getSessions(0, 100)
      setSessions(data)
      setError(null)
    } catch (err: any) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchSessions()
  }, [])

  const toggleSelect = (id: string) => {
    setSelectedIds((prev) =>
      prev.includes(id) ? prev.filter((i) => i !== id) : [...prev, id]
    )
  }

  const filtered = sessions.filter((s) => {
    const matchesSearch =
      !search || (s.task_name && s.task_name.toLowerCase().includes(search.toLowerCase())) || s.id.includes(search)
    const matchesEngine = engineFilter === 'all' || s.measurement_engine === engineFilter
    return matchesSearch && matchesEngine
  })

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-xl font-bold text-white tracking-tight">Workload Session History</h1>
          <p className="text-xs text-slate-400 mt-1">
            Browse past computing tasks, inspect telemetry reports, and select workloads for comparative analysis.
          </p>
        </div>

        {selectedIds.length >= 2 && (
          <button
            onClick={() => onNavigateToCompare(selectedIds)}
            className="flex items-center gap-2 px-4 py-2 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-bold transition shadow-lg shadow-emerald-950/40 cursor-pointer"
          >
            <GitCompare className="w-4 h-4" />
            <span>Compare {selectedIds.length} Workloads</span>
          </button>
        )}
      </div>

      {error && (
        <div className="p-3.5 rounded-lg bg-rose-950/40 border border-rose-800/50 text-rose-300 text-xs flex items-center gap-2">
          <AlertCircle className="w-4 h-4 text-rose-400" />
          <span>{error}</span>
        </div>
      )}

      {/* Filter Bar */}
      <div className="p-4 rounded-xl bg-slate-900/50 border border-slate-800 flex flex-col sm:flex-row gap-3">
        <div className="relative flex-1">
          <Search className="w-3.5 h-3.5 absolute left-3 top-2.5 text-slate-500" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search by task name or session ID..."
            className="w-full pl-9 pr-3 py-1.5 rounded-lg bg-slate-950 border border-slate-800 text-xs text-white focus:border-emerald-500 focus:outline-none"
          />
        </div>

        <div className="flex items-center gap-2">
          <Filter className="w-3.5 h-3.5 text-slate-500" />
          <select
            value={engineFilter}
            onChange={(e) => setEngineFilter(e.target.value)}
            className="bg-slate-950 border border-slate-800 text-xs text-slate-300 rounded-lg px-2.5 py-1.5 focus:outline-none"
          >
            <option value="all">All Engines</option>
            <option value="codecarbon">CodeCarbon</option>
            <option value="eco2ai">eco2AI</option>
          </select>

          <button
            onClick={fetchSessions}
            disabled={loading}
            className="p-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-400 hover:text-white transition cursor-pointer"
            title="Refresh list"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} />
          </button>
        </div>
      </div>

      {/* Sessions Table */}
      <div className="border border-slate-800 rounded-xl bg-slate-900/50 overflow-hidden">
        <table className="w-full text-left text-xs">
          <thead className="bg-slate-900 border-b border-slate-800 text-slate-400 text-[11px]">
            <tr>
              <th className="py-3 px-4 w-10">Compare</th>
              <th className="py-3 px-4">Task Name</th>
              <th className="py-3 px-4">Engine</th>
              <th className="py-3 px-4">Status</th>
              <th className="py-3 px-4">Duration</th>
              <th className="py-3 px-4">Timestamp</th>
              <th className="py-3 px-4 text-right">Action</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/60 font-mono">
            {filtered.map((s) => {
              const isSelected = selectedIds.includes(s.id)
              return (
                <tr
                  key={s.id}
                  className={`hover:bg-slate-800/30 transition ${isSelected ? 'bg-emerald-500/10' : ''}`}
                >
                  <td className="py-3 px-4 text-center">
                    <input
                      type="checkbox"
                      checked={isSelected}
                      onChange={() => toggleSelect(s.id)}
                      className="rounded text-emerald-500 focus:ring-0 cursor-pointer"
                    />
                  </td>
                  <td className="py-3 px-4 font-sans font-medium text-slate-200">
                    {s.task_name || 'Workload'}
                  </td>
                  <td className="py-3 px-4">
                    <span className="px-2 py-0.5 rounded text-[10px] uppercase font-semibold bg-slate-800 text-slate-300 border border-slate-700">
                      {s.measurement_engine}
                    </span>
                  </td>
                  <td className="py-3 px-4 font-sans">
                    <span
                      className={`px-2 py-0.5 rounded text-[10px] font-semibold ${
                        s.status === 'completed'
                          ? 'bg-emerald-500/15 text-emerald-400 border border-emerald-500/30'
                          : 'bg-amber-500/15 text-amber-400 border border-amber-500/30'
                      }`}
                    >
                      {s.status}
                    </span>
                  </td>
                  <td className="py-3 px-4 text-slate-300">
                    {s.duration_seconds ? `${s.duration_seconds.toFixed(2)}s` : '—'}
                  </td>
                  <td className="py-3 px-4 text-slate-500 text-[11px] font-sans">
                    {s.started_at ? new Date(s.started_at).toLocaleString() : '—'}
                  </td>
                  <td className="py-3 px-4 text-right font-sans">
                    <button
                      onClick={() => onSelectSession(s.id)}
                      className="inline-flex items-center gap-1 text-emerald-400 hover:text-emerald-300 font-medium cursor-pointer"
                    >
                      <span>Report</span>
                      <ArrowRight className="w-3.5 h-3.5" />
                    </button>
                  </td>
                </tr>
              )
            })}
            {filtered.length === 0 && (
              <tr>
                <td colSpan={7} className="py-12 text-center text-slate-500 font-sans">
                  No workload sessions match the criteria.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  )
}
