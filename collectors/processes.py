import psutil

def collect_processes(limit=250):
    rows = []
    for proc in psutil.process_iter(["pid", "name", "username", "memory_info", "num_threads", "exe"]):
        try:
            info = proc.info
            mem = info.get("memory_info")
            rows.append({
                "pid": info.get("pid"), "name": info.get("name") or "?",
                "username": info.get("username") or "—",
                "memory": mem.rss if mem else 0,
                "threads": info.get("num_threads") or 0,
                "exe": info.get("exe") or "—",
                "cpu": proc.cpu_percent(None),
            })
        except (psutil.Error, OSError):
            continue
    rows.sort(key=lambda item: item["cpu"], reverse=True)
    return rows[:limit]
