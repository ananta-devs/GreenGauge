# REST API Specification (FastAPI)

## 1. Base URL
`http://127.0.0.1:8000/api`

## 2. Endpoints
- `GET /health`: Health check and system readiness status.
- `GET /hardware`: Returns detected CPU, RAM, GPU, and energy measurement capabilities.
- `GET /processes`: Lists currently running processes with PID, PPID, name, CPU %, memory RSS.
- `GET /processes/{pid}`: Retrieves detailed process metadata and immediate child processes.
- `POST /tasks`: Creates a new logical task.
  - Body: `{ "name": str, "category": str, "description": str }`
- `GET /tasks`: Lists all defined tasks.
- `GET /tasks/{task_id}`: Retrieves task details.
- `POST /tasks/{task_id}/sessions/start`: Starts a new tracking session for the task.
  - Body: `{ "engine": "codecarbon" | "eco2ai", "root_pids": [int], "include_children": bool, "carbon_region": str }`
- `GET /sessions/current`: Returns the active tracking session state and live metrics.
- `POST /sessions/{session_id}/stop`: Gracefully stops the session, finalizes attribution, and writes report.
- `GET /sessions/{session_id}/report`: Returns the completed attribution and emissions report.
- `GET /sessions/{session_id}/export?format=json|csv`: Downloads session telemetry export.
- `GET /analytics/compare?session_ids=...`: Compares multiple completed sessions.
