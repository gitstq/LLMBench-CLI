#!/usr/bin/env python3
"""
Hardware Detection Module
硬件检测模块 - 自动检测CPU/GPU/RAM等硬件信息
"""

import platform
import os
import subprocess
import json
import re
from datetime import datetime


class HardwareInfo:
    """Hardware information container."""

    def __init__(self):
        self.os_name = ""
        self.os_version = ""
        self.arch = ""
        self.cpu_name = ""
        self.cpu_cores = 0
        self.cpu_threads = 0
        self.cpu_freq_mhz = 0.0
        self.ram_total_gb = 0.0
        self.ram_available_gb = 0.0
        self.gpu_name = ""
        self.gpu_vram_gb = 0.0
        self.gpu_driver = ""
        self.python_version = ""
        self.timestamp = ""

    def to_dict(self):
        """Convert to dictionary."""
        return {
            "os": f"{self.os_name} {self.os_version}",
            "arch": self.arch,
            "cpu": {
                "name": self.cpu_name,
                "cores": self.cpu_cores,
                "threads": self.cpu_threads,
                "freq_mhz": self.cpu_freq_mhz,
            },
            "ram": {
                "total_gb": round(self.ram_total_gb, 2),
                "available_gb": round(self.ram_available_gb, 2),
            },
            "gpu": {
                "name": self.gpu_name,
                "vram_gb": round(self.gpu_vram_gb, 2),
                "driver": self.gpu_driver,
            },
            "python": self.python_version,
            "timestamp": self.timestamp,
        }

    def print_table(self):
        """Print hardware info as a formatted table."""
        print("\n🖥️  Hardware Information")
        print("=" * 50)
        print(f"  📌 OS:          {self.os_name} {self.os_version}")
        print(f"  📌 Arch:        {self.arch}")
        print(f"  📌 CPU:         {self.cpu_name}")
        print(f"  📌 Cores:       {self.cpu_cores}C / {self.cpu_threads}T @ {self.cpu_freq_mhz:.0f}MHz")
        print(f"  📌 RAM:         {self.ram_total_gb:.1f}GB (Available: {self.ram_available_gb:.1f}GB)")
        if self.gpu_name:
            print(f"  📌 GPU:         {self.gpu_name}")
            print(f"  📌 VRAM:        {self.gpu_vram_gb:.1f}GB")
            print(f"  📌 Driver:      {self.gpu_driver}")
        else:
            print(f"  📌 GPU:         Not detected")
        print(f"  📌 Python:      {self.python_version}")
        print(f"  📌 Timestamp:   {self.timestamp}")
        print("=" * 50)


class HardwareDetector:
    """Cross-platform hardware detector."""

    @staticmethod
    def detect():
        """Detect all hardware information."""
        info = HardwareInfo()
        info.timestamp = datetime.now().isoformat()
        info.python_version = platform.python_version()

        # OS info
        info.os_name = platform.system()
        info.os_version = platform.release()
        info.arch = platform.machine()

        # CPU info
        HardwareDetector._detect_cpu(info)

        # RAM info
        HardwareDetector._detect_ram(info)

        # GPU info
        HardwareDetector._detect_gpu(info)

        return info

    @staticmethod
    def _detect_cpu(info):
        """Detect CPU information."""
        system = platform.system()

        if system == "Darwin":  # macOS
            try:
                result = subprocess.run(
                    ["sysctl", "-n", "machdep.cpu.brand_string"],
                    capture_output=True, text=True, timeout=5
                )
                info.cpu_name = result.stdout.strip()
            except (subprocess.SubprocessError, FileNotFoundError):
                info.cpu_name = "Apple Silicon" if info.arch == "arm64" else "Unknown CPU"

            try:
                result = subprocess.run(
                    ["sysctl", "-n", "hw.physicalcpu", "hw.logicalcpu", "hw.cpufrequency"],
                    capture_output=True, text=True, timeout=5
                )
                lines = result.stdout.strip().split("\n")
                if len(lines) >= 2:
                    info.cpu_cores = int(lines[0])
                    info.cpu_threads = int(lines[1])
                if len(lines) >= 3:
                    info.cpu_freq_mhz = int(lines[2]) / 1_000_000
            except (subprocess.SubprocessError, FileNotFoundError, ValueError):
                info.cpu_cores = os.cpu_count() or 0
                info.cpu_threads = info.cpu_cores

        elif system == "Linux":
            try:
                with open("/proc/cpuinfo", "r") as f:
                    cpuinfo = f.read()
                match = re.search(r"model name\s*:\s*(.+)", cpuinfo)
                if match:
                    info.cpu_name = match.group(1).strip()
                info.cpu_cores = len(re.findall(r"processor\s*:", cpuinfo))
                info.cpu_threads = info.cpu_cores
                freq_match = re.search(r"cpu MHz\s*:\s*([\d.]+)", cpuinfo)
                if freq_match:
                    info.cpu_freq_mhz = float(freq_match.group(1))
            except (FileNotFoundError, PermissionError):
                info.cpu_cores = os.cpu_count() or 0
                info.cpu_threads = info.cpu_cores

        elif system == "Windows":
            try:
                result = subprocess.run(
                    ["wmic", "cpu", "get", "Name,NumberOfCores,NumberOfLogicalProcessors,MaxClockSpeed", "/format:csv"],
                    capture_output=True, text=True, timeout=10
                )
                lines = [l.strip() for l in result.stdout.strip().split("\n") if l.strip() and "Name" not in l and "Node" not in l]
                if lines:
                    parts = lines[0].split(",")
                    if len(parts) >= 4:
                        info.cpu_name = parts[1].strip()
                        info.cpu_cores = int(parts[2].strip())
                        info.cpu_threads = int(parts[3].strip())
                        info.cpu_freq_mhz = float(parts[4].strip()) if len(parts) >= 5 else 0
            except (subprocess.SubprocessError, FileNotFoundError, ValueError):
                info.cpu_cores = os.cpu_count() or 0
                info.cpu_threads = info.cpu_cores
        else:
            info.cpu_cores = os.cpu_count() or 0
            info.cpu_threads = info.cpu_cores

    @staticmethod
    def _detect_ram(info):
        """Detect RAM information."""
        system = platform.system()

        if system == "Darwin":
            try:
                result = subprocess.run(
                    ["sysctl", "-n", "hw.memsize"],
                    capture_output=True, text=True, timeout=5
                )
                info.ram_total_gb = int(result.stdout.strip()) / (1024 ** 3)
            except (subprocess.SubprocessError, FileNotFoundError, ValueError):
                pass

        elif system == "Linux":
            try:
                with open("/proc/meminfo", "r") as f:
                    meminfo = f.read()
                total_match = re.search(r"MemTotal:\s+(\d+)\s+kB", meminfo)
                avail_match = re.search(r"MemAvailable:\s+(\d+)\s*kB", meminfo)
                if total_match:
                    info.ram_total_gb = int(total_match.group(1)) / (1024 ** 2)
                if avail_match:
                    info.ram_available_gb = int(avail_match.group(1)) / (1024 ** 2)
            except (FileNotFoundError, PermissionError):
                pass

        elif system == "Windows":
            try:
                result = subprocess.run(
                    ["wmic", "OS", "get", "TotalVisibleMemorySize,FreePhysicalMemory", "/format:csv"],
                    capture_output=True, text=True, timeout=10
                )
                lines = [l.strip() for l in result.stdout.strip().split("\n") if l.strip() and "Node" not in l]
                if lines:
                    parts = lines[0].split(",")
                    if len(parts) >= 2:
                        info.ram_total_gb = int(parts[1].strip()) / (1024 ** 2)
                    if len(parts) >= 3:
                        info.ram_available_gb = int(parts[2].strip()) / (1024 ** 2)
            except (subprocess.SubprocessError, FileNotFoundError, ValueError):
                pass

        # Fallback using psutil-like approach with os
        if info.ram_total_gb == 0:
            try:
                if system == "Linux":
                    info.ram_total_gb = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / (1024 ** 3)
            except (AttributeError, ValueError):
                pass

    @staticmethod
    def _detect_gpu(info):
        """Detect GPU information."""
        system = platform.system()

        # Try nvidia-smi first (works on all platforms with NVIDIA)
        try:
            result = subprocess.run(
                ["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"],
                capture_output=True, text=True, timeout=10
            )
            if result.returncode == 0:
                lines = result.stdout.strip().split("\n")
                if lines:
                    parts = [p.strip() for p in lines[0].split(",")]
                    if len(parts) >= 3:
                        info.gpu_name = parts[0]
                        mem_str = parts[1].replace("MiB", "").replace("GB", "").strip()
                        try:
                            if "MiB" in parts[1]:
                                info.gpu_vram_gb = float(mem_str) / 1024
                            else:
                                info.gpu_vram_gb = float(mem_str)
                        except ValueError:
                            pass
                        info.gpu_driver = parts[2]
                        return
        except (subprocess.SubprocessError, FileNotFoundError):
            pass

        # macOS: try system_profiler
        if system == "Darwin":
            try:
                result = subprocess.run(
                    ["system_profiler", "SPDisplaysDataType", "-json"],
                    capture_output=True, text=True, timeout=15
                )
                if result.returncode == 0:
                    data = json.loads(result.stdout)
                    displays = data.get("SPDisplaysDataType", [])
                    if displays:
                        gpu = displays[0]
                        info.gpu_name = gpu.get("chipset-model", "Apple GPU")
                        vram = gpu.get("vram", "0 MB")
                        try:
                            info.gpu_vram_gb = int(vram.replace("MB", "").strip()) / 1024
                        except ValueError:
                            pass
                        info.gpu_driver = gpu.get("sppci_bus", "metal")
            except (subprocess.SubprocessError, FileNotFoundError, json.JSONDecodeError):
                pass

        # Windows: try wmic
        elif system == "Windows":
            try:
                result = subprocess.run(
                    ["wmic", "path", "win32_videocontroller", "get", "Name,AdapterRAM,DriverVersion", "/format:csv"],
                    capture_output=True, text=True, timeout=10
                )
                lines = [l.strip() for l in result.stdout.strip().split("\n") if l.strip() and "Node" not in l]
                if lines:
                    parts = lines[0].split(",")
                    if len(parts) >= 3:
                        info.gpu_name = parts[1].strip()
                        try:
                            info.gpu_vram_gb = int(parts[2].strip()) / (1024 ** 3)
                        except ValueError:
                            pass
                        info.gpu_driver = parts[3].strip() if len(parts) >= 4 else ""
            except (subprocess.SubprocessError, FileNotFoundError, ValueError):
                pass
