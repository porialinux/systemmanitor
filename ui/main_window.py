import time
from PySide6.QtCore import Qt
from PySide6.QtGui import QDesktopServices
from PySide6.QtCore import QUrl
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout,
    QGridLayout, QFrame, QProgressBar, QTabWidget, QTableWidget,
    QTableWidgetItem, QHeaderView, QLineEdit, QAbstractItemView, QMessageBox
)
from app.config import APP_NAME, APP_VERSION, REFRESH_INTERVAL_MS
from workers.monitor_worker import MonitorWorker
from ui.widgets.sparkline import Sparkline

def fmt(value):
    value = float(value or 0)
    for unit in ("B", "KiB", "MiB", "GiB", "TiB"):
        if value < 1024 or unit == "TiB":
            return f"{value:.1f} {unit}"
        value /= 1024

def make_label(text="", name="value"):
    widget = QLabel(str(text))
    widget.setObjectName(name)
    widget.setWordWrap(True)
    widget.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
    return widget

def make_card(title):
    frame = QFrame()
    frame.setObjectName("card")
    layout = QVBoxLayout(frame)
    layout.setContentsMargins(16, 15, 16, 15)
    layout.setSpacing(9)
    heading = make_label(title, "section")
    layout.addWidget(heading)
    return frame, layout

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} {APP_VERSION}")
        self.resize(1160, 820)
        self.setMinimumSize(850, 620)
        self.cpu_history = Sparkline()
        self.ram_history = Sparkline()
        self.previous_net = None
        self.previous_time = None
        self.latest_snapshot = None
        self._build_ui()
        self.worker = MonitorWorker(REFRESH_INTERVAL_MS / 1000, self)
        self.worker.snapshot_ready.connect(self.apply_snapshot)
        self.worker.error.connect(lambda msg: self.status.setText(f"Monitor error: {msg}"))
        self.worker.start()

    def _build_ui(self):
        root = QWidget()
        outer = QVBoxLayout(root)
        outer.setContentsMargins(22, 18, 22, 14)
        outer.setSpacing(14)
        header = QHBoxLayout()
        brand = make_label("◈ systemmanitor", "brand")
        header.addWidget(brand)
        header.addStretch()
        self.host_label = make_label("Detecting host...", "muted")
        header.addWidget(self.host_label)
        refresh = QPushButton("↻  Refresh")
        refresh.clicked.connect(self.refresh_now)
        header.addWidget(refresh)
        outer.addLayout(header)

        self.tabs = QTabWidget()
        outer.addWidget(self.tabs, 1)
        self._build_overview()
        self._build_hardware()
        self._build_memory()
        self._build_storage()
        self._build_network()
        self._build_processes()
        self._build_battery()
        self._build_benchmark()
        self._build_system()
        self.status = make_label("Initializing monitor...", "status")
        outer.addWidget(self.status)
        self.setCentralWidget(root)

    def _page(self, title, subtitle):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(17, 17, 17, 17)
        layout.setSpacing(14)
        heading = make_label(title, "heading")
        layout.addWidget(heading)
        layout.addWidget(make_label(subtitle, "muted"))
        self.tabs.addTab(page, title)
        return page, layout

    def _build_overview(self):
        page, layout = self._page("Overview", "Live overview of your system.")
        self.overview_os = make_label("", "heading")
        card, box = make_card("SYSTEM IDENTITY")
        box.addWidget(self.overview_os)
        self.overview_identity = make_label()
        box.addWidget(self.overview_identity)
        layout.addWidget(card)
        grid = QGridLayout()
        grid.setSpacing(12)
        layout.addLayout(grid)
        self.metrics = {}
        for col, (key, title) in enumerate([("cpu", "PROCESSOR"), ("ram", "MEMORY"), ("swap", "SWAP")]):
            card, box = make_card(title)
            value = make_label("—", "metric")
            bar = QProgressBar()
            bar.setRange(0, 100)
            bar.setTextVisible(False)
            detail = make_label("", "muted")
            box.addWidget(value); box.addWidget(bar); box.addWidget(detail)
            grid.addWidget(card, 0, col)
            self.metrics[key] = (value, bar, detail)
        card, box = make_card("CPU ACTIVITY · LAST 2 MINUTES")
        box.addWidget(self.cpu_history)
        layout.addWidget(card)
        card, box = make_card("MEMORY ACTIVITY · LAST 2 MINUTES")
        box.addWidget(self.ram_history)
        layout.addWidget(card)
        layout.addStretch()

    def _build_hardware(self):
        page, layout = self._page("Hardware", "Processor, graphics devices and available sensors.")
        card, box = make_card("PROCESSOR")
        self.hw_cpu = make_label(); self.hw_cores = make_label(); self.hw_freq = make_label()
        for w in (self.hw_cpu, self.hw_cores, self.hw_freq): box.addWidget(w)
        layout.addWidget(card)
        card, box = make_card("GRAPHICS DEVICES")
        self.hw_gpu = make_label("GPU telemetry adapter is planned for the next monitoring phase.")
        box.addWidget(self.hw_gpu); layout.addWidget(card)
        card, box = make_card("TEMPERATURE SENSORS")
        self.hw_temp = make_label(); box.addWidget(self.hw_temp); layout.addWidget(card)
        layout.addStretch()

    def _build_memory(self):
        page, layout = self._page("Memory", "Physical memory and swap usage.")
        self.mem_labels = make_label()
        layout.addWidget(self.mem_labels)
        card, box = make_card("MEMORY USAGE HISTORY")
        box.addWidget(self.ram_history); layout.addWidget(card); layout.addStretch()

    def _build_storage(self):
        page, layout = self._page("Storage", "Mounted filesystems and disk capacity.")
        self.disk_table = self._table(["Device", "Mount point", "Filesystem", "Used", "Free"])
        layout.addWidget(self.disk_table)
        card, box = make_card("DISK I/O COUNTERS")
        self.disk_io = make_label("Collecting disk I/O...")
        box.addWidget(self.disk_io); layout.addWidget(card); layout.addStretch()

    def _build_network(self):
        page, layout = self._page("Network", "Interfaces and traffic counters.")
        self.net_speed = make_label("Download: —   Upload: —", "heading")
        layout.addWidget(self.net_speed)
        self.net_table = self._table(["Interface", "IP address", "Sent", "Received"])
        layout.addWidget(self.net_table); layout.addStretch()

    def _build_processes(self):
        page, layout = self._page("Processes", "Running processes sorted by CPU usage.")
        self.search = QLineEdit()
        self.search.setPlaceholderText("Search process name or PID...")
        self.search.textChanged.connect(self._filter_processes)
        layout.addWidget(self.search)
        self.proc_table = self._table(["PID", "Process", "CPU %", "RAM", "User", "Threads"])
        layout.addWidget(self.proc_table)
        layout.addWidget(make_label("Read-only process list in Phase 1. Process termination will require explicit confirmation.", "muted"))

    def _build_battery(self):
        page, layout = self._page("Battery", "Battery telemetry when supported by the device.")
        card, box = make_card("BATTERY STATUS")
        self.battery_info = make_label("No battery data received yet.")
        box.addWidget(self.battery_info); layout.addWidget(card); layout.addStretch()

    def _build_benchmark(self):
        page, layout = self._page("Benchmark", "Integrated benchmark suite — planned for Phase 3.")
        card, box = make_card("BENCHMARK ENGINE")
        box.addWidget(make_label("The benchmark interface is reserved in v0.2.0. CPU, memory, GPU, disk and network tests will be added in a later phase."))
        box.addWidget(make_label("Benchmarks will run only after user confirmation and will report test conditions alongside results.", "muted"))
        layout.addWidget(card); layout.addStretch()

    def _build_system(self):
        page, layout = self._page("System", "Operating system, kernel and runtime information.")
        card, box = make_card("SYSTEM INFORMATION")
        self.sys_details = make_label()
        box.addWidget(self.sys_details); layout.addWidget(card); layout.addStretch()

    def _table(self, headers):
        table = QTableWidget(0, len(headers))
        table.setHorizontalHeaderLabels(headers)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.setAlternatingRowColors(True)
        return table

    def _set_table(self, table, rows):
        table.setSortingEnabled(False)
        table.setRowCount(len(rows))
        for row_idx, row in enumerate(rows):
            for col_idx, value in enumerate(row):
                item = QTableWidgetItem(str(value))
                if col_idx == 0:
                    item.setData(Qt.ItemDataRole.UserRole, value)
                table.setItem(row_idx, col_idx, item)
        table.setSortingEnabled(True)

    def _filter_processes(self):
        if self.latest_snapshot:
            self._update_process_table(self.latest_snapshot.get("processes", []))

    def _update_process_table(self, processes):
        query = self.search.text().lower()
        rows = []
        for proc in processes:
            if query and query not in proc["name"].lower() and query not in str(proc["pid"]):
                continue
            rows.append((proc["pid"], proc["name"], f'{proc["cpu"]:.1f}',
                         fmt(proc["memory"]), proc["username"], proc["threads"]))
        self._set_table(self.proc_table, rows[:250])

    def refresh_now(self):
        if hasattr(self, "worker") and self.worker.isRunning():
            self.worker.request_refresh()
            self.status.setText("Refresh requested...")

    def apply_snapshot(self, data):
        self.latest_snapshot = data
        cpu = data["cpu"]
        mem, swap = data["memory"], data["swap"]
        self.cpu_history.add(cpu["percent"])
        self.ram_history.add(mem["percent"])
        for key, percent, detail in [
            ("cpu", cpu["percent"], f'{cpu["logical_count"]} logical CPUs'),
            ("ram", mem["percent"], f'{fmt(mem["used"])} used / {fmt(mem["total"])} total'),
            ("swap", swap["percent"], f'{fmt(swap["used"])} used / {fmt(swap["total"])} total'),
        ]:
            value, bar, desc = self.metrics[key]
            value.setText(f"{percent:.1f}%"); bar.setValue(round(percent)); desc.setText(detail)

        system = data["system"]
        self.host_label.setText(system["hostname"])
        self.overview_os.setText(system["os"])
        self.overview_identity.setText(f'Host: {system["hostname"]}    Kernel: {system["kernel"]}    Uptime: {system["uptime"]}')
        self.hw_cpu.setText(f'Logical CPUs: {cpu["logical_count"]}')
        self.hw_cores.setText(f'Physical cores: {cpu["physical_count"]}')
        self.hw_freq.setText(f'Frequency: {cpu["frequency_mhz"]:.0f} MHz' if cpu["frequency_mhz"] else "Frequency: unavailable")
        temp_lines = [f'{chip} / {entry["label"]}: {entry["current"]:.1f} °C'
                      for chip, entries in data["temperatures"].items() for entry in entries]
        self.hw_temp.setText("\\n".join(temp_lines) if temp_lines else "No readable temperature sensors detected.")
        self.mem_labels.setText(
            f'RAM total: {fmt(mem["total"])}\\nUsed: {fmt(mem["used"])}\\nAvailable: {fmt(mem["available"])}\\n'
            f'Cached: {fmt(mem["cached"])}\\nSwap total: {fmt(swap["total"])}\\nSwap used: {fmt(swap["used"])}'
        )

        partitions = data["storage"]["partitions"]
        self._set_table(self.disk_table, [
            (p["device"], p["mountpoint"], p["filesystem"],
             f'{p["percent"]:.1f}% ({fmt(p["used"])})', fmt(p["free"])) for p in partitions
        ])
        io_rows = data["storage"]["io"]
        self.disk_io.setText("\\n".join(
            f'{d["device"]}: Read {fmt(d["read_bytes"])} · Write {fmt(d["write_bytes"])}'
            for d in io_rows
        ) or "Disk I/O counters unavailable.")

        net = data["network"]
        now = time.monotonic()
        if self.previous_net is not None:
            elapsed = max(now - self.previous_time, 0.001)
            down = max(0, net["total_received"] - self.previous_net["received"]) / elapsed
            up = max(0, net["total_sent"] - self.previous_net["sent"]) / elapsed
            self.net_speed.setText(f"↓ {fmt(down)}/s     ↑ {fmt(up)}/s")
        self.previous_net = {"received": net["total_received"], "sent": net["total_sent"]}
        self.previous_time = now
        self._set_table(self.net_table, [
            (n["interface"], n["ipv4"], fmt(n["sent"]), fmt(n["received"]))
            for n in net["interfaces"]
        ])
        self._update_process_table(data["processes"])

        battery = data["battery"]
        if battery is None:
            self.battery_info.setText("Battery not detected or telemetry unavailable on this device.")
        else:
            state = "Plugged in / charging" if battery["plugged"] else "On battery"
            remaining = "Unknown"
            if battery["seconds_left"] and battery["seconds_left"] > 0:
                remaining = f'{battery["seconds_left"] // 3600}h {(battery["seconds_left"] % 3600) // 60}m'
            self.battery_info.setText(f'Charge: {battery["percent"]:.1f}%\\nStatus: {state}\\nEstimated remaining: {remaining}')

        self.sys_details.setText(
            f'Distribution / OS: {system["os"]}\\nKernel: {system["kernel"]}\\nArchitecture: {system["architecture"]}\\n'
            f'Python: {system["python"]}\\nHostname: {system["hostname"]}\\n'
            f'Boot time: {time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(system["boot_time"]))}\\n'
            f'Uptime: {system["uptime"]}\\nPID: {system["pid"]}'
        )
        self.status.setText(f'● LIVE   Updated {time.strftime("%H:%M:%S")}   Refresh interval: {REFRESH_INTERVAL_MS // 1000}s')

    def closeEvent(self, event):
        if hasattr(self, "worker") and self.worker.isRunning():
            self.worker.stop()
        super().closeEvent(event)
