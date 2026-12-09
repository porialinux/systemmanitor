import psutil

def collect_cpu():
    freq = psutil.cpu_freq()
    return {
        "percent": psutil.cpu_percent(interval=None),
        "per_cpu_percent": psutil.cpu_percent(interval=None, percpu=True),
        "logical_count": psutil.cpu_count(logical=True) or 0,
        "physical_count": psutil.cpu_count(logical=False) or 0,
        "frequency_mhz": freq.current if freq else None,
        "load_average": getattr(psutil, "getloadavg", lambda: None)(),
    }
