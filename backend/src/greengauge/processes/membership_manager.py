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
    is_excluded: bool = False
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
        if self.is_excluded:
            return 0.0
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
        # Maps root identity -> time it was attached
        self._root_attach_times: Dict[Tuple[int, float], float] = {}
        # Excluded PIDs to prevent unwanted re-discovery
        self._excluded_pids: Set[int] = set()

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
                self._root_attach_times[identity] = now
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
        return sum(1 for m in self._members.values() if not m.has_exited and not m.is_excluded)

    @property
    def total_members_count(self) -> int:
        return sum(1 for m in self._members.values() if not m.is_excluded)

    @property
    def active_members(self) -> List[MemberProcessRecord]:
        return [m for m in self._members.values() if not m.has_exited and not m.is_excluded]

    @property
    def exited_members(self) -> List[MemberProcessRecord]:
        return [m for m in self._members.values() if m.has_exited and not m.is_excluded]

    @property
    def descendant_members(self) -> List[MemberProcessRecord]:
        return [m for m in self._members.values() if not m.is_root and not m.is_excluded]

    @property
    def session_start_time(self) -> float:
        return self._session_start_time

    def add_root(self, pid: int) -> bool:
        """Adds a new root process to an active session and discovers its children."""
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
                self._root_attach_times[identity] = now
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
                if self._include_children:
                    self.discover_and_update()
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

    def remove_process(self, pid: int) -> bool:
        """Marks a process (root or child) as exited from tracking scope."""
        removed = False
        for identity in list(self._root_identities):
            if identity[0] == pid:
                self._root_identities.remove(identity)
                removed = True
        for identity, member in self._members.items():
            if identity[0] == pid and not member.has_exited:
                member.has_exited = True
                member.exit_time = time.time()
                removed = True
        return removed

    def exclude_process(self, pid: int, exclude_descendants: bool = True) -> bool:
        """
        Completely excludes a process from tracking metrics and prevents re-discovery.
        If exclude_descendants is True, any children of this process are also excluded.
        """
        self._excluded_pids.add(pid)
        pids_to_exclude = {pid}

        if exclude_descendants:
            changed = True
            while changed:
                changed = False
                for m in self._members.values():
                    if m.ppid in pids_to_exclude and m.pid not in pids_to_exclude:
                        pids_to_exclude.add(m.pid)
                        self._excluded_pids.add(m.pid)
                        changed = True

        excluded = False
        for identity in list(self._root_identities):
            if identity[0] in pids_to_exclude:
                self._root_identities.remove(identity)

        for identity in list(self._members.keys()):
            if identity[0] in pids_to_exclude:
                self._members[identity].is_excluded = True
                self._members[identity].has_exited = True
                excluded = True

        return excluded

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
                if member.has_exited or member.is_excluded:
                    continue
                try:
                    proc = psutil.Process(pid)
                    # Verify PID reuse check
                    if abs(proc.create_time() - member.create_time) > 0.05:
                        member.has_exited = True
                        member.exit_time = now
                        continue

                    # Discover children
                    parent_attach_time = member.first_seen
                    for child in proc.children(recursive=True):
                        try:
                            if child.pid in self._excluded_pids:
                                continue
                            c_identity = (child.pid, child.create_time())
                            if c_identity not in self._members:
                                c_cpu = child.cpu_times()
                                c_ctime = child.create_time()
                                c_user = float(c_cpu.user)
                                c_sys = float(c_cpu.system)
                                # If child was created at or after parent was attached to session,
                                # its entire lifetime belongs to this session; baseline CPU is 0.0.
                                # If child was already running before parent was attached, record current CPU as baseline.
                                if c_ctime >= (parent_attach_time - 0.1):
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
            if member.has_exited or member.is_excluded:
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
