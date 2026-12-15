"""Harmless bounded multi-process test workload for manual QA tracking (90s duration)."""

import os
import sys
import time
import multiprocessing

def child_worker(name: str):
    pid = os.getpid()
    print(f"[Child Worker {name}] PID: {pid} started.", flush=True)
    start = time.time()
    while time.time() - start < 180:
        sum(x * x for x in range(50000))
        time.sleep(0.05)
    print(f"[Child Worker {name}] PID: {pid} finished.", flush=True)

if __name__ == "__main__":
    parent_pid = os.getpid()
    print(f"[Parent Workload] PID: {parent_pid} started.", flush=True)

    p = multiprocessing.Process(target=child_worker, args=("Worker-1",))
    p.start()
    print(f"[Parent Workload] Spawned child PID: {p.pid}", flush=True)

    start = time.time()
    while time.time() - start < 180:
        sum(y * y for y in range(40000))
        time.sleep(0.05)

    p.join()
    print(f"[Parent Workload] PID: {parent_pid} finished.", flush=True)
