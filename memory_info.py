"""
memory_info.py
Собирает базовую информацию о системе с помощью psutil и сохраняет на диск.
Файл и папка назначения задаются через переменные окружения OUTPUT_DIR и OUTPUT_FILE.
По умолчанию пишет в /app/output/output.txt (в контейнере).
"""

import os
import json
import platform
from datetime import datetime

import psutil  # из requirements.txt

# Настройки из переменных окружения (поддержка задачи на ENV)
OUTPUT_DIR = os.getenv("OUTPUT_DIR", "/app/output")
OUTPUT_FILE = os.getenv("OUTPUT_FILE", "output.txt")
FULL_PATH = os.path.join(OUTPUT_DIR, OUTPUT_FILE)

os.makedirs(OUTPUT_DIR, exist_ok=True)

def collect_info():
    vm = psutil.virtual_memory()
    cpu_freq = psutil.cpu_freq()
    info = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "platform": {
            "system": platform.system(),
            "release": platform.release(),
            "python_version": platform.python_version(),
        },
        "cpu": {
            "physical_cores": psutil.cpu_count(logical=False),
            "logical_cores": psutil.cpu_count(logical=True),
            "freq_current_mhz": cpu_freq.current if cpu_freq else None,
        },
        "memory": {
            "total_mb": round(vm.total / (1024 ** 2), 2),
            "used_mb": round(vm.used / (1024 ** 2), 2),
            "percent": vm.percent,
        },
        "disk": [
            {
                "device": p.device,
                "mountpoint": p.mountpoint,
                "fstype": p.fstype
            } for p in psutil.disk_partitions(all=False)
        ],
    }
    return info

def main():
    data = collect_info()

    # Читаемый текст + JSON-копия на будущее
    lines = [
        "=== System Info (psutil) ===",
        f"Time (UTC): {data['timestamp']}",
        f"OS: {data['platform']['system']} {data['platform']['release']}",
        f"Python: {data['platform']['python_version']}",
        "",
        f"CPU cores: physical={data['cpu']['physical_cores']} logical={data['cpu']['logical_cores']}",
        f"CPU freq current (MHz): {data['cpu']['freq_current_mhz']}",
        "",
        f"Memory total: {data['memory']['total_mb']} MB",
        f"Memory used:  {data['memory']['used_mb']} MB",
        f"Memory usage: {data['memory']['percent']}%",
        "",
        "Disks:",
        *[f"  - {d['device']} -> {d['mountpoint']} ({d['fstype']})" for d in data["disk"]],
        "",
        "--- JSON dump below ---",
        json.dumps(data, ensure_ascii=False, indent=2),
        ""
    ]

    with open(FULL_PATH, "a", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"Saved system info to: {FULL_PATH}")

if __name__ == "__main__":
    main()
