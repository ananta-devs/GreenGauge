# User Workflow Guide

## Step 1: Create Task
The user opens GreenGauge and defines a task (e.g., "Train Scikit-Learn Model", Category: Machine Learning).

## Step 2: Select Processes
The user searches running processes and selects one or multiple process roots (e.g. `python.exe` and `pwsh.exe`). The user toggles `Automatically include child processes`.

## Step 3: Start Tracking
The user clicks **Start Tracking**. GreenGauge validates the selected PIDs, captures creation timestamps, launches the background process sampling loop and the selected measurement adapter (e.g. CodeCarbon), and returns the active session ID.

## Step 4: Normal Work Execution
The user works uninterrupted. As compiler tools, test runners, or child threads execute and exit, the sampler records their CPU times and memory footprints.

## Step 5: Stop Tracking
The user clicks **Stop Tracking**. GreenGauge shuts down the measurement engine, gathers final interval counters, runs the Task Attribution Engine, calculates CO₂e, saves the normalized session record, and displays the final report.

## Step 6: Review & Export
The user reviews task duration, task-attributed CPU energy (kWh), total estimated CO₂e (g), process hierarchy, and exports the data to JSON or CSV.
