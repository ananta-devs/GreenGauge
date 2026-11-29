# Deployment Architecture

## 1. Local-First Workstation Deployment
GreenGauge is packaged and executed as a standalone local application on the developer's workstation:

- **Host OS:** Windows 11 64-bit.
- **Backend Process:** Python service executing FastAPI via Uvicorn listening strictly on `127.0.0.1:8000`.
- **Frontend Assets:** Static Vite/React distribution served via the FastAPI backend or local Vite dev server on `127.0.0.1:5173`.
- **Database:** Local SQLite database file located in the user application data directory or workspace (`greengauge.db`).
- **Network Boundaries:** Completely isolated from external networks. No inbound or outbound internet access is required for core tracking, attribution, or report generation.
