import React from 'react'
import {
  LayoutDashboard,
  Layers,
  Activity,
  History,
  GitCompare,
} from 'lucide-react'

export type NavTab =
  | 'dashboard'
  | 'tasks'
  | 'active'
  | 'history'
  | 'compare'

interface SidebarProps {
  currentTab: NavTab
  onSelectTab: (tab: NavTab) => void
  isTrackingActive: boolean
}

export const Sidebar: React.FC<SidebarProps> = ({ currentTab, onSelectTab, isTrackingActive }) => {
  const navItems = [
    { id: 'dashboard' as NavTab, label: 'Dashboard', icon: LayoutDashboard },
    { id: 'tasks' as NavTab, label: 'Tasks & Tracking', icon: Layers },
    {
      id: 'active' as NavTab,
      label: 'Live Monitor',
      icon: Activity,
      badge: isTrackingActive ? 'LIVE' : undefined,
    },
    { id: 'history' as NavTab, label: 'Session History', icon: History },
    { id: 'compare' as NavTab, label: 'Workload Compare', icon: GitCompare },
  ]

  return (
    <aside className="w-64 border-r border-slate-800 bg-slate-900/50 flex flex-col justify-between p-4 shrink-0">
      <div className="space-y-1">
        <div className="text-[11px] font-semibold tracking-wider text-slate-500 uppercase px-3 mb-2">
          Workspace Navigation
        </div>
        {navItems.map((item) => {
          const Icon = item.icon
          const isActive = currentTab === item.id

          return (
            <button
              key={item.id}
              onClick={() => onSelectTab(item.id)}
              className={`w-full flex items-center justify-between px-3 py-2.5 rounded-lg text-sm font-medium transition cursor-pointer ${
                isActive
                  ? 'bg-emerald-500/15 text-emerald-400 border border-emerald-500/25 shadow-sm'
                  : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/60 border border-transparent'
              }`}
            >
              <div className="flex items-center gap-3">
                <Icon className={`w-4 h-4 ${isActive ? 'text-emerald-400' : 'text-slate-400'}`} />
                <span>{item.label}</span>
              </div>
              {item.badge && (
                <span className="text-[10px] font-bold px-1.5 py-0.5 rounded bg-emerald-500 text-slate-950 animate-pulse">
                  {item.badge}
                </span>
              )}
            </button>
          )
        })}
      </div>

      <div className="p-3 rounded-lg bg-slate-800/40 border border-slate-800 text-xs text-slate-400 space-y-1">
        <p className="font-semibold text-slate-300">Measurement Engine</p>
        <p className="text-[11px] text-slate-500">CodeCarbon 3.3.3 / eco2AI 0.3.12</p>
        <p className="text-[11px] text-emerald-400/90 font-medium">Proportional Task Attribution</p>
      </div>
    </aside>
  )
}
