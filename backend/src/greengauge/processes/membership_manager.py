"""Tracks process membership across lifetime of a session using (PID, create_time)."""

import time
import psutil
from typing import Dict, List, Set, Tuple, Optional
from pydantic import BaseModel, Field


class MemberProcessRecord(BaseModel):
    pid: int
    ppid: int
    create_time: float
    name: str
    is_root: bool
    first_seen: float
    last_seen: float
    has_exited: bool = False
    exit_time: Optional[float] = None
    baseline_cpu_user_sec: float = 0.0
    baseline_cpu_sys_sec: float = 0.0
    accumulated_cpu_user_sec: float = 0.0
    accumulated_cpu_sys_sec: float = 0.0
    last_known_rss_bytes: int = 0
    peak_rss_bytes: int = 0

    @property
    def identity(self) -> Tuple[int, float]:
        return self.pid, self.create_time

    @property
    def total_cpu_sec(self) -> float:
        user_delta = max(0.0, self.accumulated_cpu_user_sec - self.baseline_cpu_user_sec)
        sys_delta = max(0.0, self.accumulated_cpu_sys_sec - self.baseline_cpu_sys_sec)
        return user_delta + sys_delta


class TaskMembershipManager:
    """
    Manages process membership for a session.
    Preserves process records even when processes terminate during tracking.
    """

    def __init__(self, root_pids: List[int], include_children: bool = True):
        self._include_children = include_children
        # Maps (pid, create_time) -> MemberProcessRecord
        self._members: Dict[Tuple[int, float], MemberProcessRecord] = {}
        # Stores root identity tuples
        self._root_identities: Set[Tuple[int, float]] = set()

        # Initialize roots
        now = time.time()
        self._session_start_time = now
        for r_pid in root_pids:
            try:
                p = psutil.Process(r_pid)
                identity = (p.pid, p.create_time())
                cpu_times = p.cpu_times()
                base_user = float(cpu_times.user)
                base_sys = float(cpu_times.system)
                mem_info = p.memory_info()
                self._root_identities.add(identity)
                self._members[identity] = MemberProcessRecord(
                    pid=p.pid,
                    ppid=p.ppid(),
                    create_time=p.create_time(),
                    name=p.name(),
                    is_root=True,
                    first_seen=now,
                    last_seen=now,
                    baseline_cpu_user_sec=base_user,
                    baseline_cpu_sys_sec=base_sys,
                    accumulated_cpu_user_sec=base_user,
                    accumulated_cpu_sys_sec=base_sys,
                    last_known_rss_bytes=mem_info.rss,
                    peak_rss_bytes=mem_info.rss,
                )
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue

        # If child tracking is enabled, discover any children that already exist at initialization
        if self._include_children:
            self.discover_and_update()

    @property
    def members(self) -> Dict[Tuple[int, float], MemberProcessRecord]:
        return self._members

    @property
    def active_members_count(self) -> int:
        return sum(1 for m in self._members.values() if not m.has_exited)

    @property
    def total_members_count(self) -> int:
        return len(self._members)

    @property
    def session_start_time(self) -> float:
        return self._session_start_time

    def add_root(self, pid: int) -> bool:
        """Adds a new root process to an active session."""
        try:
            p = psutil.Process(pid)
            identity = (p.pid, p.create_time())
            if identity not in self._members:
                now = time.time()
                cpu_times = p.cpu_times()
                base_user = float(cpu_times.user)
                base_sys = float(cpu_times.system)
                mem_info = p.memory_info()
                self._root_identities.add(identity)
                self._members[identity] = MemberProcessRecord(
                    pid=p.pid,
                    ppid=p.ppid(),
                    create_time=p.create_time(),
                    name=p.name(),
                    is_root=True,
                    first_seen=now,
                    last_seen=now,
                    baseline_cpu_user_sec=base_user,
                    baseline_cpu_sys_sec=base_sys,
                    accumulated_cpu_user_sec=base_user,
                    accumulated_cpu_sys_sec=base_sys,
                    last_known_rss_bytes=mem_info.rss,
                    peak_rss_bytes=mem_info.rss,
                )
                return True
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
        return False

    def remove_root(self, pid: int) -> bool:
        """Marks a root process and removes future child discovery."""
        removed = False
        for identity in list(self._root_identities):
            if identity[0] == pid:
                self._root_identities.remove(identity)
                if identity in self._members:
                    self._members[identity].has_exited = True
                    self._members[identity].exit_time = time.time()
                removed = True
        return removed

    def discover_and_update(self) -> Set[Tuple[int, float]]:
        """
        Discovers new descendants and checks status of active members.
        Returns the set of active (pid, create_time) tuples.
        """
        now = time.time()
        active_identities: Set[Tuple[int, float]] = set()

        # 1. Discover children from active roots/members if child tracking is enabled
        if self._include_children:
            for identity in list(self._members.keys()):
                pid, ctime = identity
                member = self._members[identity]
                if member.has_exited:
                    continue
                try:
                    proc = psutil.Process(pid)
                    # Verify PID reuse check
                    if abs(proc.create_time() - member.create_time) > 0.05:
                        member.has_exited = True
                        member.exit_time = now
                        continue

                    # Discover children
                    for child in proc.children(recursive=True):
                        try:
                            c_identity = (child.pid, child.create_time())
                            if c_identity not in self._members:
                                c_cpu = child.cpu_times()
                                c_ctime = child.create_time()
                                c_user = float(c_cpu.user)
                                c_sys = float(c_cpu.system)
                                # If child was created at or after session start, its entire lifetime
                                # belongs to this session; baseline CPU is 0.0.
                                # If child was already running before session start, record its current CPU as baseline.
                                if c_ctime >= (self._session_start_time - 0.1):
                                    c_base_user = 0.0
                                    c_base_sys = 0.0
                                else:
                                    c_base_user = c_user
                                    c_base_sys = c_sys

                                c_mem = child.memory_info()
                                self._members[c_identity] = MemberProcessRecord(
                                    pid=child.pid,
                                    ppid=child.ppid(),
                                    create_time=c_ctime,
                                    name=child.name(),
                                    is_root=False,
                                    first_seen=now,
                                    last_seen=now,
                                    baseline_cpu_user_sec=c_base_user,
                                    baseline_cpu_sys_sec=c_base_sys,
                                    accumulated_cpu_user_sec=c_user,
                                    accumulated_cpu_sys_sec=c_sys,
                                    last_known_rss_bytes=c_mem.rss,
                                    peak_rss_bytes=c_mem.rss,
                                )
                        except (psutil.NoSuchProcess, psutil.AccessDenied):
                            continue
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    member.has_exited = True
                    member.exit_time = now

        # 2. Update active members
        for identity, member in self._members.items():
            if member.has_exited:
                continue
            pid, ctime = identity
            try:
                proc = psutil.Process(pid)
                # Verify PID reuse check
                if abs(proc.create_time() - member.create_time) > 0.05:
                    member.has_exited = True
                    member.exit_time = now
                    continue

                member.last_seen = now
                active_identities.add(identity)

                # Collect metrics
                cpu_times = proc.cpu_times()
                member.accumulated_cpu_user_sec = cpu_times.user
                member.accumulated_cpu_sys_sec = cpu_times.system

                mem_info = proc.memory_info()
                member.last_known_rss_bytes = mem_info.rss
                if mem_info.rss > member.peak_rss_bytes:
                    member.peak_rss_bytes = mem_info.rss

            except (psutil.NoSuchProcess, psutil.AccessDenied):
                member.has_exited = True
                member.exit_time = now

        return active_identities
