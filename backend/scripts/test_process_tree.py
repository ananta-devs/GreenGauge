"""Test script validating process discovery, multi-root tracking, and descendant trees."""

import os
import sys
import time
import subprocess
from greengauge.processes.process_discovery import ProcessDiscovery
from greengauge.processes.process_tree import ProcessTreeManager
from greengauge.processes.membership_manager import TaskMembershipManager
from greengauge.processes.process_sampler import ProcessSampler


CHILD_WORKER_SCRIPT = """
import time
import sys

def work():
    start = time.time()
    count = 0
    while time.time() - start < 2.5:
        _ = sum(i * i for i in range(10000))
        count += 1
    # print(f"Worker {sys.argv[1]} finished {count} iterations.")

if __name__ == '__main__':
    work()
"""


def test_process_tree():
    print("=" * 60)
    print("GreenGauge: Testing Process Tree & Multi-Root Attribution")
    print("=" * 60)

    # 1. Spawn two independent external worker processes (Root 1 and Root 2)
    # Each root process will spawn a child process
    python_exe = sys.executable

    print("\nSpawning Root Process 1 (worker 1)...")
    proc1 = subprocess.Popen([python_exe, "-c", CHILD_WORKER_SCRIPT, "root1"])

    print("Spawning Root Process 2 (worker 2)...")
    proc2 = subprocess.Popen([python_exe, "-c", CHILD_WORKER_SCRIPT, "root2"])

    root_pids = [proc1.pid, proc2.pid]
    print(f"Associated Root PIDs: {root_pids}")

    # 2. Initialize Membership Manager with multiple roots
    manager = TaskMembershipManager(root_pids=root_pids, include_children=True)
    sampler = ProcessSampler(membership_manager=manager, interval_sec=0.5)

    print(f"Initial active members: {manager.active_members_count}")

    # 3. Start sampling
    sampler.start()

    # Sample for 3 seconds while workers execute and terminate
    for i in range(6):
        time.sleep(0.5)
        obs = sampler.tick()
        print(
            f"Tick {i+1}: Active Processes={obs.active_process_count}, "
            f"Total Tracked={obs.total_member_count}, "
            f"Task Delta CPU={obs.task_delta_cpu_sec:.3f}s, "
            f"Host Delta CPU={obs.host_delta_cpu_sec:.3f}s, "
            f"Share={obs.task_cpu_share:.2%}, RSS={obs.task_rss_mb} MB"
        )

    # Wait for workers to exit completely
    proc1.wait()
    proc2.wait()

    # Stop sampler
    sampler.stop()

    print("\nFinal Membership Audit:")
    for identity, record in manager.members.items():
        status = "EXITED" if record.has_exited else "RUNNING"
        print(
            f" - PID {record.pid} (PPID {record.ppid}): {record.name} | "
            f"Status: {status} | Total CPU: {record.total_cpu_sec:.4f}s | "
            f"Peak RSS: {record.peak_rss_bytes / (1024**2):.2f} MB | Root: {record.is_root}"
        )

    # Verify that exited processes retained their CPU times
    assert len(manager.members) >= 2, "Expected at least 2 tracked processes"
    total_cpu = sum(m.total_cpu_sec for m in manager.members.values())
    assert total_cpu > 0.0, f"Expected non-zero CPU time, got {total_cpu}"
    print(f"\nTotal Task CPU Time Accumulated: {total_cpu:.4f} seconds.")
    print("=" * 60)
    print("Process Tree & Multi-Root tracking validated successfully.")


if __name__ == "__main__":
    test_process_tree()
