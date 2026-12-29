"""System information service."""

from __future__ import annotations

import platform
import sys
from dataclasses import dataclass


@dataclass(frozen=True)
class SystemInfo:
    """Immutable snapshot of the current system."""

    python_version: str
    os_name: str
    os_version: str
    machine: str
    processor: str
    platform_string: str


class SystemInfoService:
    """Retrieves and formats system information."""

    def get_info(self) -> SystemInfo:
        """Return fresh system information."""
        return SystemInfo(
            python_version=sys.version.split()[0],
            os_name=platform.system(),
            os_version=platform.release(),
            machine=platform.machine(),
            processor=platform.processor() or "unknown",
            platform_string=platform.platform(),
        )

    def format_info(self, info: SystemInfo | None = None) -> str:
        """Render system information as a human-readable block."""
        data = info or self.get_info()
        return "\n".join(
            [
                f"Python:    {data.python_version}",
                f"OS:        {data.os_name} {data.os_version}",
                f"Machine:   {data.machine}",
                f"Processor: {data.processor}",
                f"Platform:  {data.platform_string}",
            ]
        )