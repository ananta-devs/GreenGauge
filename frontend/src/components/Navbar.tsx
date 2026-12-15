import React from 'react'
import { ShieldCheck, Zap } from 'lucide-react'
import type { LiveSessionStatus } from '../types'

interface NavbarProps {
  currentSession: LiveSessionStatus | null
  onNavigateToLive: () => void
}

export const Navbar: React.FC<NavbarProps> = ({ currentSession, onNavigateToLive }) => {
  const isRunning = currentSession?.status === 'running'

  return (
    <header className="h-16 border-b border-slate-800 bg-slate-900/80 backdrop-blur-md px-6 flex items-center justify-between sticky top-0 z-30">
      <div className="flex items-center gap-3">
        <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-emerald-600 to-teal-400 flex items-center justify-center shadow-lg shadow-emerald-950/50">
          <Zap className="w-6 h-6 text-slate-950 fill-slate-950" />
        </div>
        <div>
          <div className="flex items-center gap-2">
            <span className="font-bold text-lg tracking-tight text-white">GreenGauge</span>
            <span className="text-[10px] uppercase tracking-wider font-semibold px-2 py-0.5 rounded-full bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
              v0.2 Local
            </span>
          </div>
          <p className="text-xs text-slate-400">Task-Specific Energy & Carbon Attribution Platform</p>
        </div>
      </div>

      <div className="flex items-center gap-4">
        {isRunning ? (
          <button
            onClick={onNavigateToLive}
            className="flex items-center gap-2.5 px-3.5 py-1.5 rounded-lg bg-emerald-500/15 border border-emerald-500/30 text-emerald-300 text-xs font-medium hover:bg-emerald-500/25 transition cursor-pointer"
          >
            <span className="relative flex h-2.5 w-2.5">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
              <span className="relative inline-flex rounded-full h-2.5 w-2.5 bg-emerald-500"></span>
            </span>
            <span>Tracking Active: <strong className="text-white font-semibold">{currentSession?.task_name || 'Workload'}</strong></span>
            <span className="text-slate-400 ml-1">({currentSession?.elapsed_seconds?.toFixed(0)}s)</span>
          </button>
        ) : (
          <div className="flex items-center gap-2 px-3 py-1 rounded-md bg-slate-800/60 border border-slate-700/60 text-xs text-slate-400">
            <span className="w-2 h-2 rounded-full bg-slate-500"></span>
            <span>Idle (Ready to track)</span>
          </div>
        )}

        <div className="flex items-center gap-1.5 text-xs text-slate-400 pl-3 border-l border-slate-800">
          <ShieldCheck className="w-4 h-4 text-emerald-400" />
          <span>Local 127.0.0.1</span>
        </div>
      </div>
    </header>
  )
}
