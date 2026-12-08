import time
import platform
import subprocess

def sysctl(key):
    return subprocess.check_output(["sysctl", "-n", key], text=True).strip()

def get_mac_specs():
    clock_info = time.get_clock_info('perf_counter')
    ram_gb = round(int(sysctl("hw.memsize")) / (1024 ** 3), 2)
    
    return {
        "OS": f"macOS {platform.mac_ver()[0]} ({platform.machine()})",
        "CPU": sysctl("machdep.cpu.brand_string"),
        "Physical Cores": sysctl("hw.physicalcpu"),
        "Logical Threads": sysctl("hw.logicalcpu"),
        "Total RAM (GB)": ram_gb,
        "Python Version": f"{platform.python_version()} ({platform.python_implementation()})",
        "Clock Implementation": clock_info.implementation,
        "Clock Resolution (sec)": clock_info.resolution,
    }

for k, v in get_mac_specs().items():
    print(f"{k}: {v}")
