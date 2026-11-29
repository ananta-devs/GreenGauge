"""Process tree traversal and descendant resolution."""

import psutil
from typing import Dict, List, Set, Tuple, Optional
from pydantic import BaseModel


class ProcessNode(BaseModel):
    pid: int
    ppid: int
    create_time: float
    name: str
    is_root: bool
    children: List["ProcessNode"] = []


class ProcessTreeManager:
    """Builds and maintains parent-child process relationship trees."""

    @classmethod
    def get_descendants(cls, pid: int, recursive: bool = True) -> List[Tuple[int, float]]:
        """
        Discovers all descendant processes spawned by a root PID.
        Returns list of (PID, create_time) tuples.
        """
        descendants: List[Tuple[int, float]] = []
        try:
            parent = psutil.Process(pid)
            children = parent.children(recursive=recursive)
            for child in children:
                try:
                    descendants.append((child.pid, child.create_time()))
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
        return descendants

    @classmethod
    def build_tree_for_roots(cls, root_pids: List[int]) -> List[ProcessNode]:
        """Builds hierarchical process nodes for one or more root PIDs."""
        tree_roots: List[ProcessNode] = []
        for r_pid in root_pids:
            try:
                p = psutil.Process(r_pid)
                node = cls._build_node_recursive(p, is_root=True)
                tree_roots.append(node)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        return tree_roots

    @classmethod
    def _build_node_recursive(cls, proc: psutil.Process, is_root: bool = False) -> ProcessNode:
        pid = proc.pid
        ppid = proc.ppid()
        ctime = proc.create_time()
        name = proc.name()

        child_nodes: List[ProcessNode] = []
        try:
            for child in proc.children(recursive=False):
                try:
                    child_nodes.append(cls._build_node_recursive(child, is_root=False))
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass

        return ProcessNode(
            pid=pid,
            ppid=ppid,
            create_time=ctime,
            name=name,
            is_root=is_root,
            children=child_nodes,
        )
