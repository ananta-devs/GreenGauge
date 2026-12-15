import type {
  Task,
  TaskCreate,
  ProcessInfo,
  StartSessionPayload,
  LiveSessionStatus,
  SessionSummary,
  SessionReport,
  HardwareProfile,
  AnalyticsSummary,
  CompareResponse,
} from '../types'

const BASE_URL = '/api'

async function request<T>(endpoint: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE_URL}${endpoint}`, {
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
    ...options,
  })

  if (!res.ok) {
    let errorDetail = `Request failed with status ${res.status}`
    try {
      const errJson = await res.json()
      if (errJson.detail) {
        errorDetail = typeof errJson.detail === 'string' ? errJson.detail : JSON.stringify(errJson.detail)
      }
    } catch {
      // ignore
    }
    throw new Error(errorDetail)
  }

  return res.json()
}

export const api = {
  // System & Hardware
  getHealth: () => request<{ status: string; service: string; version: string }>('/health'),
  getHardware: () => request<HardwareProfile>('/hardware'),
  getProcesses: (search?: string) =>
    request<ProcessInfo[]>(`/processes${search ? `?search=${encodeURIComponent(search)}` : ''}`),

  // Tasks
  createTask: (data: TaskCreate) =>
    request<Task>('/tasks', {
      method: 'POST',
      body: JSON.stringify(data),
    }),
  getTasks: () => request<Task[]>('/tasks'),
  getTask: (taskId: string) => request<Task>(`/tasks/${taskId}`),

  // Sessions
  startSession: (taskId: string, payload: StartSessionPayload) =>
    request<{ session_id: string; task_id: string; status: string }>(`/tasks/${taskId}/sessions/start`, {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  getCurrentSession: () => request<LiveSessionStatus>('/sessions/current'),
  getLiveStatus: (sessionId: string) => request<LiveSessionStatus>(`/sessions/${sessionId}/live`),
  stopSession: (sessionId: string) =>
    request<{ session_id: string; status: string; duration_seconds: number }>(`/sessions/${sessionId}/stop`, {
      method: 'POST',
    }),
  getSessions: (skip = 0, limit = 50) =>
    request<SessionSummary[]>(`/sessions?skip=${skip}&limit=${limit}`),
  getSessionReport: (sessionId: string) => request<SessionReport>(`/sessions/${sessionId}/report`),

  // Analytics
  getAnalyticsSummary: () => request<AnalyticsSummary>('/analytics/summary'),
  compareSessions: (sessionIds: string[]) =>
    request<CompareResponse>('/analytics/compare', {
      method: 'POST',
      body: JSON.stringify({ session_ids: sessionIds }),
    }),

  // Export URLs
  getExportUrl: (sessionId: string, format: 'json' | 'csv' | 'markdown') =>
    `${BASE_URL}/sessions/${sessionId}/export?format=${format}`,
}
