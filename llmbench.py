#!/usr/bin/env python3
"""
LLMBench-CLI - Main Entry Point
轻量级终端LLM硬件性能智能评测引擎 - 主入口
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))

from cli import main

if __name__ == "__main__":
    main()
