import psutil

def collect_battery():
    battery = psutil.sensors_battery()
    if battery is None:
        return None
    return {"percent": battery.percent, "plugged": battery.power_plugged,
            "seconds_left": battery.secsleft}
