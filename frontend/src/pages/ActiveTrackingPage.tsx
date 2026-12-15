import React, { useEffect, useState } from 'react'
import {
  StopCircle,
  Activity,
  Layers,
  Cpu,
  Database,
  Globe,
  AlertCircle,
  Clock,
  ArrowRight,
} from 'lucide-react'
import { api } from '../services/api'
import type { LiveSessionStatus } from '../types'

interface ActiveTrackingPageProps {
  sessionId: string | null
  onSessionStopped: (sessionId: string) => void
  onNavigateTab: (tab: any) => void
}

export const ActiveTrackingPage: React.FC<ActiveTrackingPageProps> = ({
  sessionId,
  onSessionStopped,
  onNavigateTab,
}) => {
  const [liveStatus, setLiveStatus] = useState<LiveSessionStatus | null>(null)
  const [stopping, setStopping] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const fetchLive = async () => {
    if (!sessionId) {
      try {
        const cur = await api.getCurrentSession()
        if (cur.status === 'running' && cur.session_id) {
          setLiveStatus(cur)
        } else {
          setLiveStatus(null)
        }
      } catch (err: any) {
        setError(err.message)
      }
      return
    }

    try {
      const data = await api.getLiveStatus(sessionId)
      setLiveStatus(data)
      if (data.status === 'completed') {
        onSessionStopped(sessionId)
      }
    } catch (err: any) {
      setError(err.message)
    }
  }

  useEffect(() => {
    fetchLive()
    const interval = setInterval(fetchLive, 2000)
    return () => clearInterval(interval)
  }, [sessionId])

  const handleStop = async () => {
    const targetId = sessionId || liveStatus?.session_id
    if (!targetId) return

    try {
      setStopping(true)
      await api.stopSession(targetId)
      onSessionStopped(targetId)
    } catch (err: any) {
      setError(err.message)
      setStopping(false)
    }
  }

  const formatTimer = (totalSeconds = 0) => {
    const mins = Math.floor(totalSeconds / 60)
    const secs = Math.floor(totalSeconds % 60)
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`
  }

  if (!sessionId && (!liveStatus || liveStatus.status !== 'running')) {
    return (
      <div className="p-12 text-center rounded-xl bg-slate-900/50 border border-slate-800 space-y-4">
        <div className="w-12 h-12 rounded-full bg-slate-800 flex items-center justify-center mx-auto text-slate-500">
          <Activity className="w-6 h-6" />
        </div>
        <h2 className="text-lg font-bold text-white">No Tracking Session Currently Active</h2>
        <p className="text-xs text-slate-400 max-w-md mx-auto">
          Start a new measurement session by selecting root processes in the Tasks configuration tab.
        </p>
        <button
          onClick={() => onNavigateTab('tasks')}
          className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-semibold cursor-pointer"
        >
          <span>Go to Tasks & Tracking</span>
          <ArrowRight className="w-4 h-4" />
        </button>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Top Banner with prominent Stop button */}
      <div className="p-6 rounded-xl bg-gradient-to-r from-emerald-950/70 via-slate-900 to-slate-900 border border-emerald-500/40 shadow-xl flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
        <div className="space-y-1">
          <div className="flex items-center gap-2">
            <span className="relative flex h-3 w-3">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
              <span className="relative inline-flex rounded-full h-3 w-3 bg-emerald-500"></span>
            </span>
            <span className="text-xs font-bold uppercase tracking-wider text-emerald-400">
              Live Workload Telemetry Active
            </span>
          </div>
          <h1 className="text-2xl font-bold text-white tracking-tight">
            {liveStatus?.task_name || 'Active Computing Task'}
          </h1>
          <p className="text-xs text-slate-400 font-mono">
            Session ID: {liveStatus?.session_id}
          </p>
        </div>

        <button
          onClick={handleStop}
          disabled={stopping}
          className="flex items-center gap-2.5 px-6 py-3 rounded-xl bg-rose-600 hover:bg-rose-500 text-white font-bold text-sm transition shadow-lg shadow-rose-950/50 cursor-pointer disabled:opacity-50"
        >
          <StopCircle className="w-5 h-5 fill-white/20" />
          <span>{stopping ? 'Finalizing Telemetry...' : 'Stop Tracking & Generate Report'}</span>
        </button>
      </div>

      {error && (
        <div className="p-3.5 rounded-lg bg-rose-950/40 border border-rose-800/50 text-rose-300 text-xs flex items-center gap-2">
          <AlertCircle className="w-4 h-4 text-rose-400" />
          <span>{error}</span>
        </div>
      )}

      {/* Live Metrics Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* Elapsed Duration */}
        <div className="p-5 rounded-xl bg-slate-900/50 border border-slate-800">
          <div className="flex items-center justify-between text-xs text-slate-400">
            <span>ELAPSED RUNTIME</span>
            <Clock className="w-4 h-4 text-emerald-400" />
          </div>
          <div className="mt-3">
            <span className="text-3xl font-bold font-mono text-white">
              {formatTimer(liveStatus?.elapsed_seconds)}
            </span>
            <span className="text-xs text-slate-400 ml-2">
              ({liveStatus?.elapsed_seconds?.toFixed(1)}s)
            </span>
          </div>
          <p className="text-[11px] text-slate-500 mt-2">1.0s interval sampling active</p>
        </div>

        {/* Task CPU Share */}
        <div className="p-5 rounded-xl bg-slate-900/50 border border-slate-800">
          <div className="flex items-center justify-between text-xs text-slate-400">
            <span>TASK CPU TIME SHARE</span>
            <Cpu className="w-4 h-4 text-teal-400" />
          </div>
          <div className="mt-3">
            <span className="text-3xl font-bold font-mono text-emerald-400">
              {((liveStatus?.task_cpu_share || 0) * 100).toFixed(1)}%
            </span>
          </div>
          <p className="text-[11px] text-slate-500 mt-2">
            Of total host CPU core execution time
          </p>
        </div>

        {/* Task Memory Usage */}
        <div className="p-5 rounded-xl bg-slate-900/50 border border-slate-800">
          <div className="flex items-center justify-between text-xs text-slate-400">
            <span>AGGREGATE TASK RAM</span>
            <Database className="w-4 h-4 text-indigo-400" />
          </div>
          <div className="mt-3">
            <span className="text-3xl font-bold font-mono text-white">
              {liveStatus?.task_rss_mb?.toFixed(1) || '0.0'}
            </span>
            <span className="text-xs text-slate-400 ml-1.5 font-sans">MB RSS</span>
          </div>
          <p className="text-[11px] text-slate-500 mt-2">Sum of tracked roots + descendants</p>
        </div>

        {/* Tracked Process Count */}
        <div className="p-5 rounded-xl bg-slate-900/50 border border-slate-800">
          <div className="flex items-center justify-between text-xs text-slate-400">
            <span>TRACKED PROCESS GROUP</span>
            <Layers className="w-4 h-4 text-amber-400" />
          </div>
          <div className="mt-3 flex items-baseline gap-2">
            <span className="text-3xl font-bold font-mono text-white">
              {liveStatus?.active_process_count || 0}
            </span>
            <span className="text-xs text-slate-400 font-sans">
              active / {liveStatus?.total_member_count || 0} total
            </span>
          </div>
          <p className="text-[11px] text-slate-500 mt-2">Includes auto-discovered children</p>
        </div>
      </div>

      {/* Engine & Transparency Notice */}
      <div className="p-5 rounded-xl bg-slate-900/40 border border-slate-800 space-y-3">
        <h3 className="text-sm font-semibold text-white flex items-center gap-2">
          <Globe className="w-4 h-4 text-emerald-400" />
          <span>Active Measurement Methodology & Carbon Grid</span>
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
          <div className="p-3 rounded-lg bg-slate-950 border border-slate-800">
            <span className="text-slate-400 block text-[11px]">Primary Engine:</span>
            <span className="font-semibold text-white uppercase">{liveStatus?.measurement_engine}</span>
            <p className="text-[11px] text-slate-500 mt-1">
              Final task-attributed energy is computed upon session completion using proportional CPU time allocation.
            </p>
          </div>
          <div className="p-3 rounded-lg bg-slate-950 border border-slate-800">
            <span className="text-slate-400 block text-[11px]">Grid Carbon Region:</span>
            <span className="font-semibold text-white">{liveStatus?.carbon_region || 'IN'}</span>
            <p className="text-[11px] text-slate-500 mt-1">
              Regional average grid factor will convert final electrical energy into grams of CO₂-equivalent.
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}
