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
    <header className="h-16 border-b border-slate-200 bg-white px-6 flex items-center justify-between sticky top-0 z-30">
      <div className="flex items-center gap-3">
        <div className="w-9 h-9 rounded-md bg-emerald-50 border border-emerald-200 flex items-center justify-center">
          <Zap className="w-5 h-5 text-emerald-800" />
        </div>
        <div>
          <div className="flex items-center gap-2">
            <span className="font-semibold text-lg text-slate-900">GreenGauge</span>
          </div>
          <p className="text-xs text-slate-500">Local energy and carbon tracking</p>
        </div>
      </div>

      <div className="flex items-center gap-4">
        {isRunning ? (
          <button
            onClick={onNavigateToLive}
            className="flex items-center gap-2.5 px-3.5 py-1.5 rounded-md bg-emerald-500/15 border border-emerald-500/30 text-emerald-700 text-xs font-medium hover:bg-emerald-500/25 transition cursor-pointer"
          >
            <span className="relative flex h-2.5 w-2.5">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
              <span className="relative inline-flex rounded-full h-2.5 w-2.5 bg-emerald-500"></span>
            </span>
            <span>Tracking Active: <strong className="text-slate-900 font-semibold">{currentSession?.task_name || 'Workload'}</strong></span>
            <span className="text-slate-500 ml-1">({currentSession?.elapsed_seconds?.toFixed(0)}s)</span>
          </button>
        ) : (
          <div className="flex items-center gap-2 px-3 py-1 rounded-md bg-slate-100 border border-slate-300 text-xs text-slate-500">
            <span className="w-2 h-2 rounded-full bg-slate-500"></span>
            <span>Idle (Ready to track)</span>
          </div>
        )}

        <div className="flex items-center gap-1.5 text-xs text-slate-500 pl-3 border-l border-slate-200">
          <ShieldCheck className="w-4 h-4 text-emerald-700" />
          <span>Local 127.0.0.1</span>
        </div>
      </div>
    </header>
  )
}
