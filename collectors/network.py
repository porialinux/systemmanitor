import socket
import psutil

def collect_network():
    addresses = psutil.net_if_addrs()
    counters = psutil.net_io_counters(pernic=True) or {}
    rows = []
    for name, addrs in addresses.items():
        ipv4 = next((a.address for a in addrs if a.family == socket.AF_INET), "—")
        mac = next((a.address for a in addrs if getattr(psutil, "AF_LINK", object()) == a.family), "—")
        c = counters.get(name)
        rows.append({
            "interface": name, "ipv4": ipv4, "mac": mac,
            "sent": c.bytes_sent if c else 0, "received": c.bytes_recv if c else 0,
        })
    total = psutil.net_io_counters()
    return {"interfaces": rows, "total_sent": total.bytes_sent if total else 0,
            "total_received": total.bytes_recv if total else 0}
