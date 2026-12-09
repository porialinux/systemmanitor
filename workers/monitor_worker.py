import time
import threading
import psutil
from PySide6.QtCore import QThread, Signal
from collectors.cpu import collect_cpu
from collectors.memory import collect_memory
from collectors.system import collect_system
from collectors.storage import collect_storage
from collectors.network import collect_network
from collectors.battery import collect_battery
from collectors.processes import collect_processes

class MonitorWorker(QThread):
    snapshot_ready = Signal(dict)
    error = Signal(str)

    def __init__(self, interval_seconds=2.0, parent=None):
        super().__init__(parent)
        self.interval_seconds = interval_seconds
        self._running = True
        self._refresh_requested = threading.Event()
        psutil.cpu_percent(None)
        psutil.cpu_percent(None, percpu=True)

    def request_refresh(self):
        self._refresh_requested.set()

    def stop(self):
        self._running = False
        self._refresh_requested.set()
        self.wait(3000)

    def run(self):
        while self._running:
            started = time.monotonic()
            try:
                cpu = collect_cpu()
                mem = collect_memory()
                storage = collect_storage()
                network = collect_network()
                battery = collect_battery()
                processes = collect_processes()
                try:
                    temps = psutil.sensors_temperatures() or {}
                    temperatures = {
                        key: [{"label": s.label or "Sensor", "current": s.current}
                              for s in sensors if s.current is not None]
                        for key, sensors in temps.items()
                    }
                except (AttributeError, OSError):
                    temperatures = {}
                snapshot = {
                    "timestamp": time.time(), "cpu": cpu, **mem,
                    "storage": storage, "network": network,
                    "battery": battery, "processes": processes,
                    "temperatures": temperatures, "system": collect_system(),
                }
                self.snapshot_ready.emit(snapshot)
            except Exception as exc:
                self.error.emit(str(exc))
            elapsed = time.monotonic() - started
            deadline = max(0.1, self.interval_seconds - elapsed)
            self._refresh_requested.wait(deadline)
            self._refresh_requested.clear()
