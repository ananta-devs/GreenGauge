import React, { useState, useEffect } from 'react'
import { Navbar } from './components/Navbar'
import { Sidebar, type NavTab } from './components/Sidebar'
import { DashboardPage } from './pages/DashboardPage'
import { TasksPage } from './pages/TasksPage'
import { ActiveTrackingPage } from './pages/ActiveTrackingPage'
import { ReportPage } from './pages/ReportPage'
import { HistoryPage } from './pages/HistoryPage'
import { ComparePage } from './pages/ComparePage'
import { api } from './services/api'
import type { LiveSessionStatus } from './types'

export const App: React.FC = () => {
  const [currentTab, setCurrentTab] = useState<NavTab | 'report'>('dashboard')
  const [currentSession, setCurrentSession] = useState<LiveSessionStatus | null>(null)
  const [activeSessionId, setActiveSessionId] = useState<string | null>(null)
  const [selectedReportId, setSelectedReportId] = useState<string | null>(null)
  const [compareIds, setCompareIds] = useState<string[]>([])

  // Global poll for current active session
  const checkActiveSession = async () => {
    try {
      const cur = await api.getCurrentSession()
      if (cur.status === 'running' && cur.session_id) {
        setCurrentSession(cur)
        setActiveSessionId(cur.session_id)
      } else {
        setCurrentSession(null)
      }
    } catch {
      // Backend may be starting or offline
    }
  }

  useEffect(() => {
    checkActiveSession()
    const interval = setInterval(checkActiveSession, 3000)
    return () => clearInterval(interval)
  }, [])

  const handleSessionStarted = (sessionId: string) => {
    setActiveSessionId(sessionId)
    checkActiveSession()
    setCurrentTab('active')
  }

  const handleSessionStopped = (sessionId: string) => {
    setActiveSessionId(null)
    setCurrentSession(null)
    setSelectedReportId(sessionId)
    setCurrentTab('report')
  }

  const handleSelectSessionReport = (sessionId: string) => {
    setSelectedReportId(sessionId)
    setCurrentTab('report')
  }

  const handleNavigateToCompare = (sessionIds: string[]) => {
    setCompareIds(sessionIds)
    setCurrentTab('compare')
  }

  return (
    <div className="h-screen overflow-hidden bg-slate-950 text-slate-100 flex flex-col font-sans">
      {/* Top Navbar */}
      <Navbar
        currentSession={currentSession}
        onNavigateToLive={() => setCurrentTab('active')}
      />

      <div className="flex flex-1 min-h-0 overflow-hidden">
        {/* Left Sidebar */}
        <Sidebar
          currentTab={currentTab === 'report' ? 'history' : currentTab}
          onSelectTab={(tab) => setCurrentTab(tab)}
          isTrackingActive={currentSession?.status === 'running'}
        />

        {/* Main Content Area */}
        <main className="flex-1 overflow-y-auto p-8 max-w-7xl mx-auto w-full">
          {currentTab === 'dashboard' && (
            <DashboardPage
              currentSession={currentSession}
              onNavigateTab={(tab) => setCurrentTab(tab)}
              onSelectSession={handleSelectSessionReport}
            />
          )}

          {currentTab === 'tasks' && (
            <TasksPage onSessionStarted={handleSessionStarted} />
          )}

          {currentTab === 'active' && (
            <ActiveTrackingPage
              sessionId={activeSessionId}
              onSessionStopped={handleSessionStopped}
              onNavigateTab={(tab) => setCurrentTab(tab)}
            />
          )}

          {currentTab === 'report' && selectedReportId && (
            <ReportPage
              sessionId={selectedReportId}
              onBack={() => setCurrentTab('history')}
            />
          )}

          {currentTab === 'history' && (
            <HistoryPage
              onSelectSession={handleSelectSessionReport}
              onNavigateToCompare={handleNavigateToCompare}
            />
          )}

          {currentTab === 'compare' && (
            <ComparePage
              initialSessionIds={compareIds}
              onBackToHistory={() => setCurrentTab('history')}
            />
          )}
          
        </main>
      </div>
    </div>
  )
}

export default App
