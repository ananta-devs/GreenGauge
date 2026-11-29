# Security and Privacy Policy

## 1. Local-First Boundary
- The GreenGauge service binds exclusively to loopback (`127.0.0.1`).
- No telemetry, task names, or code snippets are transmitted to external remote APIs or telemetry endpoints.

## 2. Command Execution Safety
- In Managed Workload Mode (Mode B), commands are invoked using explicit argument vectors (`subprocess.Popen(["python", "script.py"])`).
- The use of `shell=True` is prohibited to prevent shell injection vulnerabilities.

## 3. Process Information Minimization
- GreenGauge samples process performance metrics (CPU times, memory footprints).
- It does not dump process memory or inspect application address spaces.
- Process command line arguments are sanitized to avoid capturing sensitive environment variables or secrets.

## 4. Access-Denied Handling
- System processes (e.g. `csrss.exe`, anti-virus services) protected by Windows security are handled gracefully via `psutil.AccessDenied` exception guards without crashing the daemon.
