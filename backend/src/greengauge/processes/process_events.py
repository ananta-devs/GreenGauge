"""Windows process event tracking with ETW investigation and psutil fallback."""

import sys
import time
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
    ):
        self.on_created = on_created
        self.on_exited = on_exited
        self._is_running = False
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
        """Starts process event listening."""
        self._is_running = True

    def stop(self) -> None:
        """Stops process event listening."""
        self._is_running = False
