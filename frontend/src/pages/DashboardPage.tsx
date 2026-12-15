import React, { useEffect, useState } from 'react'
import {
  Zap,
  Leaf,
  Timer,
  Layers,
  ArrowRight,
  TrendingUp,
  AlertCircle,
  PlayCircle,
} from 'lucide-react'
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  Cell,
} from 'recharts'
import { api } from '../services/api'
import type { AnalyticsSummary, LiveSessionStatus, SessionSummary } from '../types'

interface DashboardPageProps {
  currentSession: LiveSessionStatus | null
  onNavigateTab: (tab: any) => void
  onSelectSession: (sessionId: string) => void
}

export const DashboardPage: React.FC<DashboardPageProps> = ({
  currentSession,
  onNavigateTab,
  onSelectSession,
}) => {
  const [summary, setSummary] = useState<AnalyticsSummary | null>(null)
  const [recentSessions, setRecentSessions] = useState<SessionSummary[]>([])
  const [error, setError] = useState<string | null>(null)

  const fetchData = async () => {
    try {
      const [sumData, sessData] = await Promise.all([
        api.getAnalyticsSummary(),
        api.getSessions(0, 5),
      ])
      setSummary(sumData)
      setRecentSessions(sessData)
      setError(null)
    } catch (err: any) {
      setError(err.message || 'Failed to fetch dashboard data')
    }
  }

  useEffect(() => {
    fetchData()
  }, [])

  const categoryChartData = summary
    ? Object.entries(summary.sessions_by_category).map(([name, count]) => ({
        name,
        count,
      }))
    : []

  const colors = ['#10b981', '#06b6d4', '#6366f1', '#f59e0b', '#ec4899', '#8b5cf6']

  return (
    <div className="space-y-6">
      {/* Welcome / Active Session Banner */}
      {currentSession?.status === 'running' ? (
        <div className="p-5 rounded-xl bg-gradient-to-r from-emerald-950/60 to-slate-900 border border-emerald-500/30 flex items-center justify-between shadow-lg">
          <div className="flex items-center gap-4">
            <div className="w-12 h-12 rounded-xl bg-emerald-500/20 border border-emerald-500/30 flex items-center justify-center text-emerald-400">
              <Zap className="w-6 h-6 animate-pulse" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <span className="text-xs font-semibold px-2 py-0.5 rounded bg-emerald-500/20 text-emerald-400 border border-emerald-500/30">
                  SESSION IN PROGRESS
                </span>
                <span className="text-xs text-slate-400">ID: {currentSession.session_id?.slice(0, 8)}...</span>
              </div>
              <h2 className="text-lg font-bold text-white mt-1">
                Tracking Task: {currentSession.task_name || 'Active Task'}
              </h2>
              <p className="text-xs text-slate-400">
                Elapsed: <span className="font-mono text-emerald-300 font-semibold">{currentSession.elapsed_seconds?.toFixed(1)}s</span> | Active processes: {currentSession.active_process_count} | Engine: {currentSession.measurement_engine}
              </p>
            </div>
          </div>
          <button
            onClick={() => onNavigateTab('active')}
            className="flex items-center gap-2 px-4 py-2 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white font-medium text-sm transition shadow-md cursor-pointer"
          >
            <span>Open Live Monitor</span>
            <ArrowRight className="w-4 h-4" />
          </button>
        </div>
      ) : (
        <div className="p-6 rounded-xl bg-slate-900/60 border border-slate-800 flex items-center justify-between">
          <div>
            <h1 className="text-xl font-bold text-white tracking-tight">Environmental Impact Overview</h1>
            <p className="text-sm text-slate-400 mt-1">
              Accurately attribute computing energy and regional CO₂e emissions to target developer workloads.
            </p>
          </div>
          <button
            onClick={() => onNavigateTab('tasks')}
            className="flex items-center gap-2 px-4 py-2.5 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white font-medium text-sm transition shadow-lg shadow-emerald-950/40 cursor-pointer"
          >
            <PlayCircle className="w-4 h-4" />
            <span>Track New Task</span>
          </button>
        </div>
      )}

      {error && (
        <div className="p-4 rounded-lg bg-rose-950/40 border border-rose-800/50 text-rose-300 text-sm flex items-center gap-3">
          <AlertCircle className="w-5 h-5 shrink-0 text-rose-400" />
          <span>{error}</span>
        </div>
      )}

      {/* KPI Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* Total Energy */}
        <div className="p-5 rounded-xl bg-slate-900/50 border border-slate-800 relative overflow-hidden">
          <div className="flex items-center justify-between text-slate-400 text-xs font-medium">
            <span>TASK ATTRIBUTED ENERGY</span>
            <Zap className="w-4 h-4 text-emerald-400" />
          </div>
          <div className="mt-3">
            <span className="text-2xl font-bold text-white font-mono">
              {summary ? (summary.total_attributed_energy_kwh * 1000).toFixed(4) : '0.0000'}
            </span>
            <span className="text-xs text-slate-400 ml-1.5 font-sans">Wh</span>
          </div>
          <div className="mt-2 text-[11px] text-slate-500">
            {summary ? summary.total_attributed_energy_kwh.toExponential(3) : '0'} kWh total
          </div>
        </div>

        {/* Total CO2e */}
        <div className="p-5 rounded-xl bg-slate-900/50 border border-slate-800 relative overflow-hidden">
          <div className="flex items-center justify-between text-slate-400 text-xs font-medium">
            <span>ESTIMATED CO₂e EMISSIONS</span>
            <Leaf className="w-4 h-4 text-teal-400" />
          </div>
          <div className="mt-3">
            <span className="text-2xl font-bold text-white font-mono">
              {summary ? summary.total_attributed_co2e_g.toFixed(3) : '0.000'}
            </span>
            <span className="text-xs text-slate-400 ml-1.5 font-sans">g CO₂e</span>
          </div>
          <div className="mt-2 text-[11px] text-slate-500">
            Regional grid carbon factor applied
          </div>
        </div>

        {/* Green Score */}
        <div className="p-5 rounded-xl bg-slate-900/50 border border-slate-800 relative overflow-hidden">
          <div className="flex items-center justify-between text-slate-400 text-xs font-medium">
            <span>GREEN EFFICIENCY SCORE</span>
            <TrendingUp className="w-4 h-4 text-emerald-400" />
          </div>
          <div className="mt-3 flex items-baseline gap-2">
            <span className="text-3xl font-bold text-emerald-400 font-mono">
              {summary?.green_score != null ? summary.green_score : '—'}
            </span>
            <span className="text-xs text-slate-400 font-sans">/ 100</span>
          </div>
          <div className="mt-2 text-[11px] text-slate-500">
            Log-normalized against 1.0 mWh baseline
          </div>
        </div>

        {/* Sessions & Time */}
        <div className="p-5 rounded-xl bg-slate-900/50 border border-slate-800 relative overflow-hidden">
          <div className="flex items-center justify-between text-slate-400 text-xs font-medium">
            <span>COMPLETED WORKLOADS</span>
            <Timer className="w-4 h-4 text-indigo-400" />
          </div>
          <div className="mt-3">
            <span className="text-2xl font-bold text-white font-mono">
              {summary ? summary.completed_sessions : 0}
            </span>
            <span className="text-xs text-slate-400 ml-1.5 font-sans">sessions</span>
          </div>
          <div className="mt-2 text-[11px] text-slate-500">
            Avg duration: {summary ? summary.avg_session_duration_seconds.toFixed(1) : 0}s
          </div>
        </div>
      </div>

      {/* Charts & Breakdown */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Categories Bar Chart */}
        <div className="lg:col-span-2 p-5 rounded-xl bg-slate-900/50 border border-slate-800">
          <h3 className="text-sm font-semibold text-white mb-4 flex items-center gap-2">
            <Layers className="w-4 h-4 text-emerald-400" />
            <span>Workload Distribution by Category</span>
          </h3>
          {categoryChartData.length > 0 ? (
            <div className="h-60 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={categoryChartData}>
                  <XAxis dataKey="name" stroke="#64748b" fontSize={11} tickLine={false} />
                  <YAxis stroke="#64748b" fontSize={11} tickLine={false} allowDecimals={false} />
                  <Tooltip
                    contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px' }}
                    labelStyle={{ color: '#e2e8f0', fontWeight: 'bold' }}
                  />
                  <Bar dataKey="count" radius={[4, 4, 0, 0]}>
                    {categoryChartData.map((_, index) => (
                      <Cell key={`cell-${index}`} fill={colors[index % colors.length]} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <div className="h-60 flex flex-col items-center justify-center text-slate-500 text-sm">
              <p>No tracked sessions recorded yet.</p>
              <button
                onClick={() => onNavigateTab('tasks')}
                className="mt-3 text-xs text-emerald-400 hover:underline cursor-pointer"
              >
                Track your first task &rarr;
              </button>
            </div>
          )}
        </div>

        {/* Engine Breakdown */}
        <div className="p-5 rounded-xl bg-slate-900/50 border border-slate-800">
          <h3 className="text-sm font-semibold text-white mb-4">Measurement Engines</h3>
          <div className="space-y-4">
            <div className="p-3.5 rounded-lg bg-slate-800/40 border border-slate-700/60">
              <div className="flex items-center justify-between text-xs mb-1">
                <span className="font-semibold text-white">CodeCarbon 3.3.3</span>
                <span className="font-mono text-emerald-400 font-bold">
                  {summary?.sessions_by_engine['codecarbon'] || 0} runs
                </span>
              </div>
              <p className="text-[11px] text-slate-400">RAPL / Windows EMI hardware interface with process proportional attribution.</p>
            </div>

            <div className="p-3.5 rounded-lg bg-slate-800/40 border border-slate-700/60">
              <div className="flex items-center justify-between text-xs mb-1">
                <span className="font-semibold text-white">eco2AI 0.3.12</span>
                <span className="font-mono text-teal-400 font-bold">
                  {summary?.sessions_by_engine['eco2ai'] || 0} runs
                </span>
              </div>
              <p className="text-[11px] text-slate-400">Analytical TDP power modeling with regional emission factors.</p>
            </div>

            <div className="pt-2 border-t border-slate-800 text-[11px] text-slate-500">
              Independent execution ensures zero double-counting between measurement libraries.
            </div>
          </div>
        </div>
      </div>

      {/* Recent Sessions Table */}
      <div className="p-5 rounded-xl bg-slate-900/50 border border-slate-800">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-sm font-semibold text-white">Recent Workload Sessions</h3>
          <button
            onClick={() => onNavigateTab('history')}
            className="text-xs text-emerald-400 hover:text-emerald-300 font-medium transition cursor-pointer"
          >
            View All Sessions &rarr;
          </button>
        </div>

        {recentSessions.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-800 text-slate-400 font-medium">
                  <th className="pb-2.5">Task Name</th>
                  <th className="pb-2.5">Engine</th>
                  <th className="pb-2.5">Status</th>
                  <th className="pb-2.5">Duration</th>
                  <th className="pb-2.5 text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60">
                {recentSessions.map((s) => (
                  <tr key={s.id} className="hover:bg-slate-800/30 transition">
                    <td className="py-3 font-medium text-slate-200">
                      {s.task_name || 'Workload'}
                    </td>
                    <td className="py-3">
                      <span className="px-2 py-0.5 rounded text-[10px] uppercase font-semibold bg-slate-800 text-slate-300 border border-slate-700">
                        {s.measurement_engine}
                      </span>
                    </td>
                    <td className="py-3">
                      <span
                        className={`px-2 py-0.5 rounded text-[10px] font-semibold ${
                          s.status === 'completed'
                            ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20'
                            : 'bg-amber-500/10 text-amber-400 border border-amber-500/20'
                        }`}
                      >
                        {s.status}
                      </span>
                    </td>
                    <td className="py-3 font-mono text-slate-400">
                      {s.duration_seconds ? `${s.duration_seconds.toFixed(1)}s` : '—'}
                    </td>
                    <td className="py-3 text-right">
                      <button
                        onClick={() => onSelectSession(s.id)}
                        className="text-emerald-400 hover:text-emerald-300 font-medium cursor-pointer"
                      >
                        View Report &rarr;
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <p className="text-xs text-slate-500 py-4 text-center">No session history found yet.</p>
        )}
      </div>
    </div>
  )
}
