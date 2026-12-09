import psutil

def collect_storage():
    rows = []
    for part in psutil.disk_partitions(all=False):
        try:
            usage = psutil.disk_usage(part.mountpoint)
            rows.append({
                "device": part.device, "mountpoint": part.mountpoint,
                "filesystem": part.fstype, "used": usage.used,
                "free": usage.free, "total": usage.total, "percent": usage.percent,
            })
        except (OSError, PermissionError):
            continue
    io = psutil.disk_io_counters(perdisk=True)
    io_rows = []
    if io:
        for name, counters in io.items():
            io_rows.append({"device": name, "read_bytes": counters.read_bytes,
                            "write_bytes": counters.write_bytes,
                            "read_count": counters.read_count, "write_count": counters.write_count})
    return {"partitions": rows, "io": io_rows}
