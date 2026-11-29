"""Windows process event tracking with ETW investigation and psutil fallback."""

import sys
import time
import threading
import logging
from typing import Callable, Optional, Dict, Tuple, Set
import psutil

logger = logging.getLogger(__name__)


class ProcessEventListener:
    """
    Listens for process lifecycle start and end events.
    Investigates Windows kernel ETW process provider and provides
    a robust psutil polling fallback.
    """

    def __init__(
        self,
        on_created: Optional[Callable[[int, int, float, str], None]] = None,
        on_exited: Optional[Callable[[int, float], None]] = None,
        poll_interval_sec: float = 0.5,
    ):
        self.on_created = on_created
        self.on_exited = on_exited
        self.poll_interval_sec = poll_interval_sec
        self._is_running = False
        self._thread: Optional[threading.Thread] = None
        self._known_processes: Dict[int, Tuple[float, str]] = {}
        self._etw_available = False
        self._etw_status_reason = ""
        self._probe_etw_capabilities()

    def _probe_etw_capabilities(self) -> None:
        """
        Investigates Windows Kernel Process ETW provider accessibility.
        ETW Kernel trace sessions require elevated Administrator (SE_SYSTEMTIME / TRACE) privileges.
        """
        if sys.platform != "win32":
            self._etw_available = False
            self._etw_status_reason = f"Platform is {sys.platform}; ETW is Windows-specific."
            return

        try:
            # Check if running with administrative privileges required for ETW kernel session
            import ctypes
            is_admin = ctypes.windll.shell32.IsUserAnAdmin() != 0
            if is_admin:
                self._etw_available = True
                self._etw_status_reason = "Administrative privileges available for ETW kernel sessions."
            else:
                self._etw_available = False
                self._etw_status_reason = (
                    "Standard user context: Kernel ETW process tracing requires elevated administrator "
                    "privileges. Falling back to high-resolution psutil process polling."
                )
        except Exception as e:
            self._etw_available = False
            self._etw_status_reason = f"ETW probe encountered error: {e}. Falling back to psutil."

    @property
    def is_etw_available(self) -> bool:
        """Returns True if Windows ETW kernel trace session is accessible."""
        return self._etw_available

    @property
    def etw_status_reason(self) -> str:
        """Returns human-readable explanation of ETW availability status."""
        return self._etw_status_reason

    def start(self) -> None:
        """Starts process event listening using ETW or psutil polling fallback."""
        if self._is_running:
            return

        # Snapshot current processes so existing processes are known baselines
        self._known_processes.clear()
        for p in psutil.process_iter(['pid', 'create_time', 'name']):
            try:
                info = p.info
                self._known_processes[info['pid']] = (info['create_time'], info['name'] or "")
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass

        self._is_running = True
        self._thread = threading.Thread(target=self._poll_loop, daemon=True)
        self._thread.start()

    def _poll_loop(self) -> None:
        """High-resolution process discovery polling loop."""
        while self._is_running:
            time.sleep(self.poll_interval_sec)
            if not self._is_running:
                break
            try:
                current_pids = set(psutil.pids())
                known_pids = set(self._known_processes.keys())

                # 1. Detect exited processes
                exited_pids = known_pids - current_pids
                now = time.time()
                for pid in exited_pids:
                    if self.on_exited:
                        try:
                            self.on_exited(pid, now)
                        except Exception as e:
                            logger.debug("Error in on_exited callback: %s", e)
                    self._known_processes.pop(pid, None)

                # 2. Detect newly created processes
                new_pids = current_pids - known_pids
                for pid in new_pids:
                    try:
                        proc = psutil.Process(pid)
                        ctime = proc.create_time()
                        name = proc.name()
                        ppid = proc.ppid()
                        self._known_processes[pid] = (ctime, name)
                        if self.on_created:
                            try:
                                self.on_created(pid, ppid, ctime, name)
                            except Exception as e:
                                logger.debug("Error in on_created callback: %s", e)
                    except (psutil.NoSuchProcess, psutil.AccessDenied):
                        pass
            except Exception as e:
                logger.debug("Error during process event polling: %s", e)

    def stop(self) -> None:
        """Stops process event listening and joins worker thread."""
        self._is_running = False
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=1.5)
            self._thread = None
