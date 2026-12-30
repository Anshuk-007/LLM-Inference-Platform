import subprocess
import time
from prometheus_client import Gauge, start_http_server

GPU_UTIL = Gauge("gpu_utilization_percent", "GPU utilization percentage")
GPU_MEMORY_USED = Gauge("gpu_memory_used_mb", "GPU memory used in MB")
GPU_MEMORY_TOTAL = Gauge("gpu_memory_total_mb", "Total GPU memory in MB")
GPU_TEMP = Gauge("gpu_temperature_celsius", "GPU temperature")
GPU_POWER = Gauge("gpu_power_watts", "GPU power consumption")

def collect_metrics():
    try:
        result = subprocess.check_output([
            "nvidia-smi",
            "--query-gpu=utilization.gpu,memory.used,memory.total,temperature.gpu,power.draw",
            "--format=csv,noheader,nounits"
        ], text=True)

        values = [float(x.strip()) for x in result.strip().split(",")]

        GPU_UTIL.set(values[0])
        GPU_MEMORY_USED.set(values[1])
        GPU_MEMORY_TOTAL.set(values[2])
        GPU_TEMP.set(values[3])
        GPU_POWER.set(values[4])

    except Exception as error:
        print("GPU monitoring error:", error)

if __name__ == "__main__":
    start_http_server(8001)
    print("GPU exporter running at http://localhost:8001/metrics")

    while True:
        collect_metrics()
        time.sleep(2)
