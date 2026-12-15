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
    { id:'dashboard' as NavTab, label:'Dashboard', icon: LayoutDashboard },
    { id:'tasks' as NavTab, label:'Tasks & Tracking', icon: Layers },
    {
      id:'active' as NavTab,
      label:'Live Monitor',
      icon: Activity,
      badge: isTrackingActive ? 'LIVE' : undefined,
    },
    { id:'history' as NavTab, label:'Session History', icon: History },
    { id:'compare' as NavTab, label:'Workload Compare', icon: GitCompare },
  ]

  return (
    <aside className="w-60 border-r border-slate-200 bg-white flex flex-col justify-between p-4 shrink-0">
      <div className="space-y-1">
        <div className="text-xs font-semibold text-slate-500 px-3 mb-2">
          Project menu
        </div>
        {navItems.map((item) => {
          const Icon = item.icon
          const isActive = currentTab === item.id

          return (
            <button
              key={item.id}
              onClick={() => onSelectTab(item.id)}
              className={`w-full flex items-center justify-between px-3 py-2.5 rounded-md text-sm font-medium transition cursor-pointer ${
 isActive
 ? 'bg-emerald-50 text-emerald-800 border border-emerald-200'
 :'text-slate-600 hover:text-slate-900 hover:bg-slate-50 border border-transparent'
 }`}
            >
              <div className="flex items-center gap-3">
                <Icon className={`w-4 h-4 ${isActive ? 'text-emerald-700' :'text-slate-500'}`} />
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

      <div className="p-3 rounded-md bg-slate-50 border border-slate-200 text-xs text-slate-500 space-y-1">
        <p className="font-semibold text-slate-700">Measurement Engine</p>
        <p className="text-[11px] text-slate-500">CodeCarbon 3.3.3 / eco2AI 0.3.12</p>
        <p className="text-[11px] text-emerald-700 font-medium">Proportional Task Attribution</p>
      </div>
    </aside>
  )
}
