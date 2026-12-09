import os
import platform
import socket
import time
import psutil

def collect_system():
    boot = psutil.boot_time()
    seconds = max(0, int(time.time() - boot))
    days, rem = divmod(seconds, 86400)
    hours, rem = divmod(rem, 3600)
    minutes = rem // 60
    try:
        import distro
        os_name = distro.name(pretty=True) or platform.system()
    except ImportError:
        os_name = platform.system()
        if os.name == "posix" and os.path.exists("/etc/os-release"):
            try:
                for line in open("/etc/os-release", encoding="utf-8"):
                    if line.startswith("PRETTY_NAME="):
                        os_name = line.split("=", 1)[1].strip().strip('"')
                        break
            except OSError:
                pass
    return {
        "os": os_name, "kernel": platform.release(),
        "architecture": platform.machine(), "python": platform.python_version(),
        "hostname": socket.gethostname(), "boot_time": boot,
        "uptime": f"{days} days, {hours} hours, {minutes} minutes",
        "pid": os.getpid(),
    }
