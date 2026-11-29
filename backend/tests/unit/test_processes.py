"""Unit tests for process tracking and membership manager."""

import os
import time
import pytest
from greengauge.processes.process_discovery import ProcessDiscovery, ProcessSummary
from greengauge.processes.process_tree import ProcessTreeManager
from greengauge.processes.membership_manager import TaskMembershipManager, MemberProcessRecord


def test_process_discovery_list():
    procs = ProcessDiscovery.list_processes()
    assert len(procs) > 0
    current_pid = os.getpid()
    found = [p for p in procs if p.pid == current_pid]
    assert len(found) == 1
    assert found[0].name != ""


def test_process_discovery_by_pid():
    current_pid = os.getpid()
    proc = ProcessDiscovery.get_process_by_pid(current_pid)
    assert proc is not None
    assert proc.pid == current_pid
    assert proc.create_time > 0.0

    # Non-existent PID
    none_proc = ProcessDiscovery.get_process_by_pid(99999999)
    assert none_proc is None


def test_membership_manager_multi_root():
    current_pid = os.getpid()
    manager = TaskMembershipManager(root_pids=[current_pid], include_children=False)
    assert manager.active_members_count == 1
    assert manager.total_members_count == 1

    # Add invalid PID
    added = manager.add_root(99999999)
    assert added is False

    # Check update
    active = manager.discover_and_update()
    assert len(active) == 1
    for identity in active:
        assert identity[0] == current_pid


def test_pid_reuse_handling():
    # Construct a synthetic member record with a simulated old create_time
    manager = TaskMembershipManager(root_pids=[os.getpid()], include_children=False)
    # Tamper create_time to simulate PID recycled by OS
    current_id = list(manager.members.keys())[0]
    pid, real_ctime = current_id
    manager.members[current_id].create_time = real_ctime - 5000.0

    # Running discover_and_update should detect mismatch and mark process as exited
    active = manager.discover_and_update()
    assert len(active) == 0
    assert manager.members[current_id].has_exited is True
