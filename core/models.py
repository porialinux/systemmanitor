from dataclasses import dataclass, field
from typing import Any

@dataclass
class MonitorSnapshot:
    timestamp: float
    cpu_percent: float
    per_cpu_percent: list[float]
    cpu_frequency_mhz: float | None
    memory: dict[str, Any]
    swap: dict[str, Any]
    disks: list[dict[str, Any]] = field(default_factory=list)
    network_interfaces: list[dict[str, Any]] = field(default_factory=list)
    network_total: dict[str, int] = field(default_factory=dict)
    battery: dict[str, Any] | None = None
    processes: list[dict[str, Any]] = field(default_factory=list)
    temperatures: dict[str, list[dict[str, Any]]] = field(default_factory=dict)
