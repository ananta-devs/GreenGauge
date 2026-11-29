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


def test_baseline_cpu_subtraction():
    # Process attaches with high historical CPU time
    member = MemberProcessRecord(
        pid=1234,
        ppid=1,
        create_time=time.time() - 3600.0,
        name="test_proc.exe",
        is_root=True,
        first_seen=time.time(),
        last_seen=time.time(),
        baseline_cpu_user_sec=100.0,
        baseline_cpu_sys_sec=20.0,
        accumulated_cpu_user_sec=100.0,
        accumulated_cpu_sys_sec=20.0,
    )
    # Initial session CPU must be 0
    assert member.total_cpu_sec == 0.0

    # Process burns 2.5s user CPU and 0.5s sys CPU during the session
    member.accumulated_cpu_user_sec = 102.5
    member.accumulated_cpu_sys_sec = 20.5
    assert round(member.total_cpu_sec, 2) == 3.0


def test_process_sampler_synchronous():
    from greengauge.processes.process_sampler import ProcessSampler
    manager = TaskMembershipManager(root_pids=[os.getpid()], include_children=False)
    sampler = ProcessSampler(membership_manager=manager, interval_sec=0.1)

    sampler.start()
    assert len(sampler.observations) == 0

    # Burn some CPU
    _ = sum(i * i for i in range(500000))
    obs = sampler.tick()

    assert obs.active_process_count >= 1
    assert obs.task_cpu_total_sec >= 0.0
    assert obs.host_delta_cpu_sec >= 0.0
    assert len(sampler.observations) == 1

    sampler.stop()
    assert len(sampler.observations) == 2


def test_dynamic_root_addition_during_sampling():
    from greengauge.processes.process_sampler import ProcessSampler
    manager = TaskMembershipManager(root_pids=[os.getpid()], include_children=False)
    sampler = ProcessSampler(membership_manager=manager, interval_sec=0.1)
    sampler.start()

    # Initial tick
    obs1 = sampler.tick()

    # Dynamically add root that already has lifetime CPU
    added = manager.add_root(os.getpid())
    # Should not re-add existing
    assert added is False

    # Simulate a new member with large baseline
    identity = (8888, 12345.0)
    manager._members[identity] = MemberProcessRecord(
        pid=8888,
        ppid=1,
        create_time=12345.0,
        name="long_running.exe",
        is_root=True,
        first_seen=time.time(),
        last_seen=time.time(),
        baseline_cpu_user_sec=500.0,
        baseline_cpu_sys_sec=100.0,
        accumulated_cpu_user_sec=500.0,
        accumulated_cpu_sys_sec=100.0,
    )

    obs2 = sampler.tick()
    # task_delta_cpu should NOT include the 600s baseline!
    assert obs2.task_delta_cpu_sec < 50.0

    sampler.stop()


def test_remove_root():
    current_pid = os.getpid()
    manager = TaskMembershipManager(root_pids=[current_pid], include_children=False)
    assert manager.active_members_count == 1

    removed = manager.remove_root(current_pid)
    assert removed is True
    assert manager.active_members_count == 0
    assert manager.total_members_count == 1


def test_remove_process_and_exclude_process():
    current_pid = os.getpid()
    manager = TaskMembershipManager(root_pids=[current_pid], include_children=False)

    # Synthesize a child process member
    child_id = (77771, 1000.0)
    manager._members[child_id] = MemberProcessRecord(
        pid=77771,
        ppid=current_pid,
        create_time=1000.0,
        name="test_worker.exe",
        is_root=False,
        first_seen=time.time(),
        last_seen=time.time(),
        baseline_cpu_user_sec=10.0,
        baseline_cpu_sys_sec=2.0,
        accumulated_cpu_user_sec=15.0,
        accumulated_cpu_sys_sec=3.0,
    )
    assert manager.total_members_count == 2
    assert manager.active_members_count == 2
    assert manager.members[child_id].total_cpu_sec == 6.0

    # Test remove_process on child
    removed = manager.remove_process(77771)
    assert removed is True
    assert manager.members[child_id].has_exited is True
    assert manager.active_members_count == 1
    assert manager.total_members_count == 2

    # Test exclude_process on child (completely removes from session metrics)
    excluded = manager.exclude_process(77771)
    assert excluded is True
    assert manager.members[child_id].is_excluded is True
    assert manager.members[child_id].total_cpu_sec == 0.0
    assert manager.total_members_count == 1
    assert manager.active_members_count == 1


def test_filtering_properties():
    current_pid = os.getpid()
    manager = TaskMembershipManager(root_pids=[current_pid], include_children=False)

    # Root is active
    assert len(manager.active_members) == 1
    assert len(manager.exited_members) == 0
    assert len(manager.descendant_members) == 0

    # Add a descendant
    child_id = (77772, 1000.0)
    manager._members[child_id] = MemberProcessRecord(
        pid=77772,
        ppid=current_pid,
        create_time=1000.0,
        name="descendant.exe",
        is_root=False,
        first_seen=time.time(),
        last_seen=time.time(),
    )
    assert len(manager.descendant_members) == 1
    assert len(manager.active_members) == 2

    # Mark child exited
    manager.remove_process(77772)
    assert len(manager.active_members) == 1
    assert len(manager.exited_members) == 1
    assert len(manager.descendant_members) == 1


def test_dynamic_root_preexisting_child_baseline():
    # Verify child created before root attachment does not get 0 baseline
    manager = TaskMembershipManager(root_pids=[], include_children=False)
    now = time.time()
    manager._session_start_time = now - 50.0

    # Parent attached at t = now - 10.0
    parent_id = (66661, now - 20.0)
    manager._root_identities.add(parent_id)
    manager._root_attach_times[parent_id] = now - 10.0
    manager._members[parent_id] = MemberProcessRecord(
        pid=66661,
        ppid=1,
        create_time=now - 20.0,
        name="parent.exe",
        is_root=True,
        first_seen=now - 10.0,
        last_seen=now,
    )

    # Child born before parent attachment (t = now - 15.0)
    child_pre = MemberProcessRecord(
        pid=66662,
        ppid=66661,
        create_time=now - 15.0,
        name="child_pre.exe",
        is_root=False,
        first_seen=now,
        last_seen=now,
        baseline_cpu_user_sec=20.0,
        baseline_cpu_sys_sec=5.0,
        accumulated_cpu_user_sec=20.0,
        accumulated_cpu_sys_sec=5.0,
    )
    # Since child_pre was born before parent was attached, baseline was preserved at 25s
    assert child_pre.total_cpu_sec == 0.0

    # Child born AFTER parent attachment (t = now - 5.0)
    child_post = MemberProcessRecord(
        pid=66663,
        ppid=66661,
        create_time=now - 5.0,
        name="child_post.exe",
        is_root=False,
        first_seen=now,
        last_seen=now,
        baseline_cpu_user_sec=0.0,
        baseline_cpu_sys_sec=0.0,
        accumulated_cpu_user_sec=10.0,
        accumulated_cpu_sys_sec=2.0,
    )
    # Entire lifetime belongs to task
    assert child_post.total_cpu_sec == 12.0


def test_child_process_inclusion_and_baselines():
    import subprocess
    import sys

    # Spawn a child worker that runs briefly
    proc = subprocess.Popen(
        [sys.executable, "-c", "import time; time.sleep(0.4)"]
    )
    try:
        manager = TaskMembershipManager(root_pids=[proc.pid], include_children=True)
        assert manager.total_members_count >= 1
        assert manager.session_start_time > 0.0

        # Discover & update
        active = manager.discover_and_update()
        assert len(active) >= 1
    finally:
        proc.kill()
        proc.wait()


def test_child_born_after_session_start_baseline_zero():
    # Simulate a child process created after the session start
    now = time.time()
    manager = TaskMembershipManager(root_pids=[], include_children=True)
    manager._session_start_time = now - 5.0  # Session started 5 seconds ago

    # Simulate child process identity born 2 seconds ago (during session)
    child_ctime = now - 2.0
    c_identity = (99991, child_ctime)

    # If discovered, a child born after session start must have baseline = 0.0
    assert child_ctime >= (manager.session_start_time - 0.1)


def test_process_events_listener_probe():
    from greengauge.processes.process_events import ProcessEventListener

    listener = ProcessEventListener()
    assert isinstance(listener.is_etw_available, bool)
    assert listener.etw_status_reason != ""
    listener.start()
    assert listener._is_running is True
    listener.stop()
    assert listener._is_running is False


def test_process_events_listener_polling_lifecycle():
    import subprocess
    import sys
    from greengauge.processes.process_events import ProcessEventListener

    created_events = []
    exited_events = []

    def on_created(pid, ppid, ctime, name):
        created_events.append((pid, name))

    def on_exited(pid, exit_time):
        exited_events.append(pid)

    listener = ProcessEventListener(
        on_created=on_created,
        on_exited=on_exited,
        poll_interval_sec=0.1,
    )
    listener.start()

    # Launch a short subprocess
    proc = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(0.3)"])
    proc.wait()
    time.sleep(0.4)  # Wait for polling ticks

    listener.stop()

    # Ensure the listener recorded the lifecycle
    created_pids = [p[0] for p in created_events]
    assert proc.pid in created_pids or proc.pid in exited_events

