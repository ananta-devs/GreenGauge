import React, { useEffect, useState } from 'react'
import {
  Plus,
  Play,
  Search,
  CheckSquare,
  Square,
  RefreshCw,
  Cpu,
  Layers,
  AlertCircle,
  FolderGit2,
} from 'lucide-react'
import { api } from '../services/api'
import type { Task, TaskCategory, ProcessInfo, StartSessionPayload } from '../types'

interface TasksPageProps {
  onSessionStarted: (sessionId: string) => void
}

const CATEGORIES: TaskCategory[] = [
  'Coding',
  'Compiling',
  'Testing',
  'Machine Learning',
  'Data Processing',
  'Image Processing',
  'Audio Processing',
  'Video Processing',
  'General Computing',
  'Other',
]

export const TasksPage: React.FC<TasksPageProps> = ({ onSessionStarted }) => {
  const [tasks, setTasks] = useState<Task[]>([])
  const [selectedTask, setSelectedTask] = useState<Task | null>(null)
  const [isCreatingTask, setIsCreatingTask] = useState(false)

  // New task form state
  const [taskName, setTaskName] = useState('')
  const [taskCategory, setTaskCategory] = useState<TaskCategory>('Coding')
  const [taskDesc, setTaskDesc] = useState('')
  const [taskProject, setTaskProject] = useState('')

  // Process discovery state
  const [processes, setProcesses] = useState<ProcessInfo[]>([])
  const [processSearch, setProcessSearch] = useState('')
  const [selectedPids, setSelectedPids] = useState<number[]>([])
  const [includeChildren, setIncludeChildren] = useState(true)
  const [measurementEngine, setMeasurementEngine] = useState<'codecarbon' | 'eco2ai'>('codecarbon')
  const [carbonRegion, setCarbonRegion] = useState('IN')

  const [loading, setLoading] = useState(false)
  const [procLoading, setProcLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const fetchTasks = async () => {
    try {
      setLoading(true)
      const data = await api.getTasks()
      setTasks(data)
      if (data.length > 0 && !selectedTask) {
        setSelectedTask(data[0])
      }
    } catch (err: any) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const fetchProcesses = async () => {
    try {
      setProcLoading(true)
      const data = await api.getProcesses(processSearch)
      setProcesses(data)
    } catch (err: any) {
      setError(err.message)
    } finally {
      setProcLoading(false)
    }
  }

  useEffect(() => {
    fetchTasks()
    fetchProcesses()
  }, [])

  const handleCreateTask = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!taskName.trim()) return

    try {
      setLoading(true)
      const newTask = await api.createTask({
        name: taskName.trim(),
        category: taskCategory,
        description: taskDesc.trim() || undefined,
        project_name: taskProject.trim() || undefined,
      })
      setTasks([newTask, ...tasks])
      setSelectedTask(newTask)
      setIsCreatingTask(false)
      setTaskName('')
      setTaskDesc('')
      setTaskProject('')
      setError(null)
    } catch (err: any) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const togglePid = (pid: number) => {
    setSelectedPids((prev) =>
      prev.includes(pid) ? prev.filter((p) => p !== pid) : [...prev, pid]
    )
  }

  const handleStartTracking = async () => {
    if (!selectedTask) {
      setError('Please select or create a task first.')
      return
    }
    if (selectedPids.length === 0) {
      setError('Please select at least one process to track.')
      return
    }

    try {
      setLoading(true)
      const payload: StartSessionPayload = {
        root_pids: selectedPids,
        include_children: includeChildren,
        measurement_engine: measurementEngine,
        tracking_mode: 'process',
        measurement_interval_sec: 1.0,
        carbon_region: carbonRegion,
      }
      const res = await api.startSession(selectedTask.id, payload)
      onSessionStarted(res.session_id)
    } catch (err: any) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-white tracking-tight">Task & Workload Configuration</h1>
          <p className="text-xs text-slate-400 mt-1">
            Associate multiple process roots and launch task-specific energy & carbon tracking.
          </p>
        </div>
        <button
          onClick={() => setIsCreatingTask(!isCreatingTask)}
          className="flex items-center gap-2 px-3.5 py-2 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-semibold transition cursor-pointer"
        >
          <Plus className="w-4 h-4" />
          <span>{isCreatingTask ? 'Close Form' : 'New Task'}</span>
        </button>
      </div>

      {error && (
        <div className="p-3.5 rounded-lg bg-rose-950/40 border border-rose-800/50 text-rose-300 text-xs flex items-center justify-between">
          <div className="flex items-center gap-2">
            <AlertCircle className="w-4 h-4 text-rose-400" />
            <span>{error}</span>
          </div>
          <button onClick={() => setError(null)} className="text-rose-400 hover:text-white text-xs ml-4">
            Dismiss
          </button>
        </div>
      )}

      {/* Create Task Modal / Dropdown Card */}
      {isCreatingTask && (
        <form onSubmit={handleCreateTask} className="p-5 rounded-xl bg-slate-900 border border-emerald-500/40 space-y-4">
          <div className="flex items-center justify-between pb-3 border-b border-slate-800">
            <h2 className="text-sm font-bold text-white flex items-center gap-2">
              <Layers className="w-4 h-4 text-emerald-400" />
              <span>Define New Computing Task</span>
            </h2>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1">Task Name *</label>
              <input
                type="text"
                value={taskName}
                onChange={(e) => setTaskName(e.target.value)}
                placeholder="e.g. Train BERT Classifier / Compile GreenGauge"
                className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-white text-xs focus:border-emerald-500 focus:outline-none"
                required
              />
            </div>

            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1">Category *</label>
              <select
                value={taskCategory}
                onChange={(e) => setTaskCategory(e.target.value as TaskCategory)}
                className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-white text-xs focus:border-emerald-500 focus:outline-none"
              >
                {CATEGORIES.map((cat) => (
                  <option key={cat} value={cat}>
                    {cat}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1">Project Name (Optional)</label>
              <input
                type="text"
                value={taskProject}
                onChange={(e) => setTaskProject(e.target.value)}
                placeholder="e.g. GreenGauge MCA Project"
                className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-white text-xs focus:border-emerald-500 focus:outline-none"
              />
            </div>

            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1">Description (Optional)</label>
              <input
                type="text"
                value={taskDesc}
                onChange={(e) => setTaskDesc(e.target.value)}
                placeholder="Brief goal of this computing task"
                className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-white text-xs focus:border-emerald-500 focus:outline-none"
              />
            </div>
          </div>

          <div className="flex justify-end gap-2 pt-2">
            <button
              type="button"
              onClick={() => setIsCreatingTask(false)}
              className="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs cursor-pointer"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={loading}
              className="px-4 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-semibold cursor-pointer disabled:opacity-50"
            >
              Save Task
            </button>
          </div>
        </form>
      )}

      {/* Main Layout: Left = Task Selector, Right = Process Picker & Tracking Config */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left: Task List */}
        <div className="p-4 rounded-xl bg-slate-900/50 border border-slate-800 space-y-3">
          <div className="flex items-center justify-between">
            <h3 className="text-xs font-bold text-slate-400 uppercase tracking-wider">Select Active Task</h3>
            <span className="text-[11px] text-slate-500">{tasks.length} tasks</span>
          </div>

          <div className="space-y-2 max-h-[500px] overflow-y-auto pr-1">
            {tasks.map((t) => {
              const isSelected = selectedTask?.id === t.id
              return (
                <div
                  key={t.id}
                  onClick={() => setSelectedTask(t)}
                  className={`p-3 rounded-lg border transition cursor-pointer text-left ${
                    isSelected
                      ? 'bg-emerald-500/15 border-emerald-500/40 text-white'
                      : 'bg-slate-950/60 border-slate-800/80 text-slate-300 hover:border-slate-700'
                  }`}
                >
                  <div className="flex items-center justify-between text-xs mb-1">
                    <span className="font-semibold">{t.name}</span>
                    <span className="px-1.5 py-0.5 rounded text-[10px] font-medium bg-slate-800 text-emerald-400 border border-slate-700">
                      {t.category}
                    </span>
                  </div>
                  {t.project_name && (
                    <p className="text-[11px] text-slate-400 flex items-center gap-1 mt-0.5">
                      <FolderGit2 className="w-3 h-3 text-slate-500" />
                      <span>{t.project_name}</span>
                    </p>
                  )}
                  {t.description && <p className="text-[11px] text-slate-500 mt-1 line-clamp-1">{t.description}</p>}
                </div>
              )
            })}
            {tasks.length === 0 && (
              <p className="text-xs text-slate-500 py-6 text-center">No tasks defined yet. Click "New Task" above.</p>
            )}
          </div>
        </div>

        {/* Right: Process Picker & Launch Options */}
        <div className="lg:col-span-2 space-y-4">
          {/* Tracking Configuration Card */}
          <div className="p-4 rounded-xl bg-slate-900/50 border border-slate-800 space-y-4">
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <div>
                <h3 className="text-sm font-bold text-white flex items-center gap-2">
                  <Cpu className="w-4 h-4 text-emerald-400" />
                  <span>Tracking Scope for: <span className="text-emerald-400">{selectedTask?.name || 'No task selected'}</span></span>
                </h3>
              </div>
              <button
                onClick={handleStartTracking}
                disabled={loading || selectedPids.length === 0 || !selectedTask}
                className="flex items-center gap-2 px-4 py-2 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-bold transition shadow-lg shadow-emerald-950/50 cursor-pointer disabled:opacity-40 disabled:cursor-not-allowed"
              >
                <Play className="w-3.5 h-3.5 fill-white" />
                <span>Start Tracking ({selectedPids.length} roots)</span>
              </button>
            </div>

            {/* Options grid */}
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs">
              {/* Include descendants */}
              <label className="flex items-center gap-2 p-2.5 rounded-lg bg-slate-950 border border-slate-800 cursor-pointer">
                <input
                  type="checkbox"
                  checked={includeChildren}
                  onChange={(e) => setIncludeChildren(e.target.checked)}
                  className="rounded text-emerald-500 focus:ring-0"
                />
                <span className="text-slate-300 font-medium">Include child processes</span>
              </label>

              {/* Measurement Engine */}
              <div className="p-2.5 rounded-lg bg-slate-950 border border-slate-800">
                <span className="text-slate-400 block mb-1 text-[11px]">Measurement Engine:</span>
                <select
                  value={measurementEngine}
                  onChange={(e) => setMeasurementEngine(e.target.value as any)}
                  className="w-full bg-slate-900 border border-slate-700 rounded px-2 py-1 text-white focus:outline-none"
                >
                  <option value="codecarbon">CodeCarbon (Windows EMI / RAPL)</option>
                  <option value="eco2ai">eco2AI (TDP Power Model)</option>
                </select>
              </div>

              {/* Carbon Region */}
              <div className="p-2.5 rounded-lg bg-slate-950 border border-slate-800">
                <span className="text-slate-400 block mb-1 text-[11px]">Grid Carbon Region:</span>
                <select
                  value={carbonRegion}
                  onChange={(e) => setCarbonRegion(e.target.value)}
                  className="w-full bg-slate-900 border border-slate-700 rounded px-2 py-1 text-white focus:outline-none"
                >
                  <option value="IN">India (708 gCO₂e/kWh)</option>
                  <option value="GLOBAL">Global Default (475 gCO₂e/kWh)</option>
                  <option value="US">United States (386 gCO₂e/kWh)</option>
                  <option value="EU">European Union (255 gCO₂e/kWh)</option>
                  <option value="GB">United Kingdom (207 gCO₂e/kWh)</option>
                </select>
              </div>
            </div>

            {/* Process Search & Table */}
            <div className="space-y-3">
              <div className="flex items-center justify-between gap-3">
                <div className="relative flex-1">
                  <Search className="w-3.5 h-3.5 absolute left-3 top-2.5 text-slate-500" />
                  <input
                    type="text"
                    value={processSearch}
                    onChange={(e) => setProcessSearch(e.target.value)}
                    placeholder="Search by process name (e.g. python, Code, cmd, node)..."
                    className="w-full pl-9 pr-3 py-1.5 rounded-lg bg-slate-950 border border-slate-800 text-xs text-white focus:border-emerald-500 focus:outline-none"
                  />
                </div>
                <button
                  onClick={fetchProcesses}
                  disabled={procLoading}
                  className="p-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-400 hover:text-white transition cursor-pointer"
                  title="Refresh process list"
                >
                  <RefreshCw className={`w-3.5 h-3.5 ${procLoading ? 'animate-spin' : ''}`} />
                </button>
              </div>

              {/* Table */}
              <div className="max-h-80 overflow-y-auto border border-slate-800 rounded-lg bg-slate-950">
                <table className="w-full text-left text-xs">
                  <thead className="sticky top-0 bg-slate-900 border-b border-slate-800 text-slate-400 text-[11px]">
                    <tr>
                      <th className="py-2 px-3 w-10">Track</th>
                      <th className="py-2 px-3">PID</th>
                      <th className="py-2 px-3">Process Name</th>
                      <th className="py-2 px-3">CPU %</th>
                      <th className="py-2 px-3">RAM</th>
                      <th className="py-2 px-3">Executable Path</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-800/60 font-mono">
                    {processes.map((p) => {
                      const isSelected = selectedPids.includes(p.pid)
                      return (
                        <tr
                          key={p.pid}
                          onClick={() => togglePid(p.pid)}
                          className={`hover:bg-slate-800/40 transition cursor-pointer ${
                            isSelected ? 'bg-emerald-500/10' : ''
                          }`}
                        >
                          <td className="py-2 px-3 text-center" onClick={(e) => e.stopPropagation()}>
                            <button
                              onClick={() => togglePid(p.pid)}
                              className="text-emerald-400 cursor-pointer"
                            >
                              {isSelected ? (
                                <CheckSquare className="w-4 h-4 text-emerald-400" />
                              ) : (
                                <Square className="w-4 h-4 text-slate-600" />
                              )}
                            </button>
                          </td>
                          <td className="py-2 px-3 text-slate-400">{p.pid}</td>
                          <td className="py-2 px-3 font-sans font-medium text-slate-200">
                            {p.name}
                          </td>
                          <td className="py-2 px-3 text-slate-300">{p.cpu_percent.toFixed(1)}%</td>
                          <td className="py-2 px-3 text-slate-300">{p.rss_mb.toFixed(1)} MB</td>
                          <td className="py-2 px-3 font-sans text-[11px] text-slate-500 max-w-xs truncate" title={p.exe_path || ''}>
                            {p.exe_path || '—'}
                          </td>
                        </tr>
                      )
                    })}
                    {processes.length === 0 && (
                      <tr>
                        <td colSpan={6} className="py-6 text-center text-slate-500 font-sans">
                          No matching processes found.
                        </td>
                      </tr>
                    )}
                  </tbody>
                </table>
              </div>

              <div className="flex items-center justify-between text-[11px] text-slate-500 px-1">
                <span>Selected: <strong className="text-emerald-400">{selectedPids.length}</strong> process roots</span>
                <span>(PID, process creation time) ensures precise identity against PID reuse</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
