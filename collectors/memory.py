import psutil

def collect_memory():
    vm = psutil.virtual_memory()
    sw = psutil.swap_memory()
    return {
        "memory": {"total": vm.total, "used": vm.used, "available": vm.available,
                   "percent": vm.percent, "cached": getattr(vm, "cached", 0)},
        "swap": {"total": sw.total, "used": sw.used, "percent": sw.percent},
    }
