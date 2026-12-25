
import logging
import platform
import time
from typing import Any

import psutil

from iris.agents.base_agent import BaseAgent

logger = logging.getLogger(__name__)


class SystemAgent(BaseAgent):

    def __init__(self):

        super().__init__(
            name="System Agent",
            description="Monitors computer resources and system information."
        )

        self.start_time = time.time()

        logger.info("System Agent initialized.")

    def get_cpu_usage(self) -> float:

        return psutil.cpu_percent(interval=1)

    def get_memory_usage(self) -> dict[str, Any]:

        memory = psutil.virtual_memory()

        return {
            "total_gb": round(memory.total / (1024 ** 3), 2),
            "used_gb": round(memory.used / (1024 ** 3), 2),
            "available_gb": round(memory.available / (1024 ** 3), 2),
            "percent": memory.percent
        }

    def get_disk_usage(self) -> dict[str, Any]:

        disk = psutil.disk_usage("/" if platform.system() != "Windows" else "C:\\")

        return {
            "total_gb": round(disk.total / (1024 ** 3), 2),
            "used_gb": round(disk.used / (1024 ** 3), 2),
            "free_gb": round(disk.free / (1024 ** 3), 2),
            "percent": disk.percent
        }

    def get_system_info(self) -> dict[str, str]:

        return {
            "system": platform.system(),
            "release": platform.release(),
            "version": platform.version(),
            "processor": platform.processor(),
            "architecture": platform.machine()
        }

    def get_uptime(self) -> float:

        return round(time.time() - psutil.boot_time(), 2)

    def execute(
        self,
        user_input: str,
        context: dict[str, Any] | None = None
    ) -> str:

        if not isinstance(user_input, str) or not user_input.strip():
            raise ValueError("System request cannot be empty.")

        command = user_input.lower().strip()

        if "cpu" in command or "processor usage" in command:

            usage = self.get_cpu_usage()

            return f"Current CPU usage: {usage}%"

        if "ram" in command or "memory usage" in command:

            memory = self.get_memory_usage()

            return (
                f"RAM Usage: {memory['used_gb']} GB / "
                f"{memory['total_gb']} GB "
                f"({memory['percent']}%)"
            )

        if "disk" in command or "storage" in command:

            disk = self.get_disk_usage()

            return (
                f"Disk Usage: {disk['used_gb']} GB / "
                f"{disk['total_gb']} GB "
                f"({disk['percent']}%)"
            )

        if "system information" in command or "operating system" in command:

            info = self.get_system_info()

            return (
                f"Operating System: {info['system']}\n"
                f"Version: {info['release']}\n"
                f"Processor: {info['processor']}\n"
                f"Architecture: {info['architecture']}"
            )

        if "uptime" in command:

            uptime_hours = self.get_uptime() / 3600

            return f"System uptime: {uptime_hours:.2f} hours"

        return (
            "I can check CPU usage, RAM usage, disk usage, "
            "system information, and uptime."
        )
