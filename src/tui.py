#!/usr/bin/env python3
"""
TUI Module - Terminal User Interface
终端用户界面模块 - 实时可视化仪表盘
"""

import time
import threading
import os
import sys


class TUIModule:
    """Lightweight terminal UI for real-time benchmark progress."""

    def __init__(self, hw_info=None):
        self.hw_info = hw_info
        self._running = False
        self._thread = None
        self._start_time = time.time()
        self._spinner_chars = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
        self._spinner_idx = 0

    def start(self):
        """Start TUI display."""
        self._running = True
        self._start_time = time.time()

        # Clear screen
        self._clear()

        # Print header
        self._print_header()

        # Start spinner thread
        self._thread = threading.Thread(target=self._spin, daemon=True)
        self._thread.start()

    def stop(self):
        """Stop TUI display."""
        self._running = False
        if self._thread:
            self._thread.join(timeout=2)
        print()

    def _spin(self):
        """Animate spinner."""
        while self._running:
            elapsed = time.time() - self._start_time
            mins, secs = divmod(int(elapsed), 60)
            spinner = self._spinner_chars[self._spinner_idx % len(self._spinner_chars)]
            self._spinner_idx += 1

            # Move cursor up and update
            sys.stdout.write(f"\r  {spinner} Elapsed: {mins:02d}:{secs:02d}   ")
            sys.stdout.flush()
            time.sleep(0.1)

    def _clear(self):
        """Clear terminal screen."""
        os.system("cls" if os.name == "nt" else "clear")

    def _print_header(self):
        """Print benchmark header."""
        print("╔══════════════════════════════════════════════════════════╗")
        print("║  🚀 LLMBench-CLI - LLM Hardware Performance Benchmark ║")
        print("║     轻量级终端LLM硬件性能智能评测引擎                   ║")
        print("╚══════════════════════════════════════════════════════════╝")
        print()

        if self.hw_info:
            print(f"  🖥️  {self.hw_info.os_name} {self.hw_info.os_version} | "
                  f"{self.hw_info.arch} | "
                  f"CPU: {self.hw_info.cpu_cores}C/{self.hw_info.cpu_threads}T | "
                  f"RAM: {self.hw_info.ram_total_gb:.1f}GB")
            if self.hw_info.gpu_name:
                print(f"  🎮  GPU: {self.hw_info.gpu_name} | VRAM: {self.hw_info.gpu_vram_gb:.1f}GB")
            print()

        print("  📊 Running benchmark...")
        print("  ─────────────────────────────────────────────────────")
        print()


class ProgressBar:
    """Simple progress bar for terminal."""

    def __init__(self, total, width=40):
        self.total = total
        self.width = width
        self.current = 0

    def update(self, current):
        """Update progress bar."""
        self.current = min(current, self.total)
        filled = int(self.width * self.current / self.total)
        bar = "█" * filled + "░" * (self.width - filled)
        pct = self.current / self.total * 100
        sys.stdout.write(f"\r  [{bar}] {pct:.1f}% ({self.current}/{self.total})")
        sys.stdout.flush()

    def finish(self):
        """Complete progress bar."""
        self.update(self.total)
        print()


class ColorScheme:
    """Terminal color scheme (ANSI)."""

    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"
    BG_GREEN = "\033[42m"
    BG_RED = "\033[41m"

    @staticmethod
    def supports_color():
        """Check if terminal supports colors."""
        if os.name == "nt":
            try:
                import ctypes
                kernel32 = ctypes.windll.kernel32
                return kernel32.GetConsoleMode(kernel32.GetStdHandle(-11)) & 0x004
            except Exception:
                return False
        return hasattr(sys.stdout, "isatty") and sys.stdout.isatty()

    @staticmethod
    def disable():
        """Disable all colors."""
        ColorScheme.RESET = ""
        ColorScheme.BOLD = ""
        ColorScheme.DIM = ""
        ColorScheme.RED = ""
        ColorScheme.GREEN = ""
        ColorScheme.YELLOW = ""
        ColorScheme.BLUE = ""
        ColorScheme.MAGENTA = ""
        ColorScheme.CYAN = ""
        ColorScheme.WHITE = ""
        ColorScheme.BG_GREEN = ""
        ColorScheme.BG_RED = ""

    @staticmethod
    def score_color(score, thresholds=(50, 100, 200)):
        """Return color based on TTFT score (lower is better)."""
        if score <= thresholds[0]:
            return ColorScheme.GREEN
        elif score <= thresholds[1]:
            return ColorScheme.YELLOW
        else:
            return ColorScheme.RED
