#!/usr/bin/env python3
"""
CLI Module - Command Line Interface
命令行界面模块
"""

import argparse
import sys
import os

from benchmark import BenchmarkRunner
from hardware import HardwareDetector
from reporter import ReportGenerator
from tui import TUIModule
from __init__ import __version__


def create_parser():
    """Create argument parser."""
    parser = argparse.ArgumentParser(
        prog="llmbench",
        description="🚀 LLMBench-CLI - Lightweight Terminal LLM Hardware Performance Benchmark Engine",
        epilog="轻量级终端LLM硬件性能智能评测引擎 | Zero Dependencies · Cross-Platform",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument("-v", "--version", action="version", version=f"LLMBench-CLI v{__version__}")

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Benchmark command
    bench_parser = subparsers.add_parser("bench", help="Run LLM performance benchmark", aliases=["run"])
    bench_parser.add_argument("--model", "-m", type=str, default=None,
                              help="Target model name (e.g., 'llama-3-8b', 'qwen-7b')")
    bench_parser.add_argument("--endpoint", "-e", type=str, default=None,
                              help="LLM API endpoint URL (e.g., 'http://localhost:11434')")
    bench_parser.add_argument("--api-key", "-k", type=str, default=None,
                              help="API key for authentication")
    bench_parser.add_argument("--rounds", "-r", type=int, default=5,
                              help="Number of benchmark rounds (default: 5)")
    bench_parser.add_argument("--prompt", "-p", type=str, default=None,
                              help="Custom test prompt")
    bench_parser.add_argument("--prompt-file", "-f", type=str, default=None,
                              help="File containing test prompts (one per line)")
    bench_parser.add_argument("--max-tokens", "-t", type=int, default=256,
                              help="Maximum tokens to generate (default: 256)")
    bench_parser.add_argument("--format", "-F", type=str, default="table",
                              choices=["table", "json", "csv", "markdown"],
                              help="Output format (default: table)")
    bench_parser.add_argument("--output", "-o", type=str, default=None,
                              help="Output file path")
    bench_parser.add_argument("--no-tui", action="store_true",
                              help="Disable TUI dashboard, use plain output")
    bench_parser.add_argument("--parallel", type=int, default=1,
                              help="Number of parallel requests (default: 1)")
    bench_parser.add_argument("--timeout", type=int, default=60,
                              help="Request timeout in seconds (default: 60)")
    bench_parser.add_argument("--compare", type=str, nargs="+", default=None,
                              help="Compare multiple endpoints (format: name:url)")

    # Hardware detect command
    hw_parser = subparsers.add_parser("hw", help="Detect and display hardware info", aliases=["hardware"])
    hw_parser.add_argument("--format", "-F", type=str, default="table",
                           choices=["table", "json"],
                           help="Output format (default: table)")

    # History command
    hist_parser = subparsers.add_parser("history", help="View benchmark history")
    hist_parser.add_argument("--limit", "-n", type=int, default=10,
                             help="Number of recent results to show (default: 10)")
    hist_parser.add_argument("--format", "-F", type=str, default="table",
                             choices=["table", "json", "csv"],
                             help="Output format (default: table)")

    # Export command
    export_parser = subparsers.add_parser("export", help="Export benchmark results")
    export_parser.add_argument("--format", "-F", type=str, default="json",
                               choices=["json", "csv", "markdown", "html"],
                               help="Export format (default: json)")
    export_parser.add_argument("--output", "-o", type=str, default=None,
                               help="Output file path")
    export_parser.add_argument("--all", action="store_true",
                               help="Export all history")

    return parser


def main():
    """Main entry point."""
    parser = create_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    try:
        if args.command in ("bench", "run"):
            cmd_bench(args)
        elif args.command in ("hw", "hardware"):
            cmd_hardware(args)
        elif args.command == "history":
            cmd_history(args)
        elif args.command == "export":
            cmd_export(args)
    except KeyboardInterrupt:
        print("\n⚠️  Benchmark interrupted by user.")
        sys.exit(130)
    except Exception as e:
        print(f"\n❌ Error: {e}", file=sys.stderr)
        sys.exit(1)


def cmd_bench(args):
    """Execute benchmark command."""
    # Detect hardware
    hw_info = HardwareDetector.detect()

    # Prepare prompts
    prompts = []
    if args.prompt:
        prompts = [args.prompt]
    elif args.prompt_file:
        with open(args.prompt_file, "r", encoding="utf-8") as f:
            prompts = [line.strip() for line in f if line.strip()]
    else:
        prompts = _default_prompts()

    # Initialize runner
    runner = BenchmarkRunner(
        endpoint=args.endpoint,
        model=args.model,
        api_key=args.api_key,
        max_tokens=args.max_tokens,
        timeout=args.timeout,
        parallel=args.parallel,
    )

    # Show TUI or plain progress
    if not args.no_tui:
        tui = TUIModule(hw_info)
        tui.start()

    # Run benchmark
    results = runner.run(prompts, rounds=args.rounds, compare=args.compare)

    if not args.no_tui:
        tui.stop()

    # Generate report
    reporter = ReportGenerator(results, hw_info)
    output = reporter.generate(format=args.format)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output)
        print(f"\n📄 Results saved to: {args.output}")
    else:
        print(output)

    # Save to history
    reporter.save_history()


def cmd_hardware(args):
    """Execute hardware detection command."""
    hw_info = HardwareDetector.detect()

    if args.format == "json":
        import json
        print(json.dumps(hw_info.to_dict(), indent=2, ensure_ascii=False))
    else:
        hw_info.print_table()


def cmd_history(args):
    """Execute history command."""
    reporter = ReportGenerator(None, None)
    history = reporter.load_history(limit=args.limit)

    if not history:
        print("📭 No benchmark history found.")
        return

    if args.format == "json":
        import json
        print(json.dumps(history, indent=2, ensure_ascii=False))
    elif args.format == "csv":
        _print_history_csv(history)
    else:
        _print_history_table(history)


def cmd_export(args):
    """Execute export command."""
    reporter = ReportGenerator(None, None)
    history = reporter.load_history(limit=None if args.all else 10)

    if not history:
        print("📭 No benchmark history to export.")
        return

    output = reporter.export_history(history, format=args.format)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output)
        print(f"📄 Exported to: {args.output}")
    else:
        print(output)


def _default_prompts():
    """Return default benchmark prompts."""
    return [
        "Explain the concept of recursion in programming with a simple example.",
        "Write a short poem about artificial intelligence and its future.",
        "What are the main differences between TCP and UDP protocols?",
        "Describe the water cycle in simple terms.",
        "Summarize the key principles of clean code architecture.",
    ]


def _print_history_table(history):
    """Print history as a formatted table."""
    header = f"{'Date':<20} {'Model':<25} {'Endpoint':<30} {'TTFT':<10} {'TPS':<10} {'Memory':<12}"
    print(f"\n📊 Benchmark History")
    print("=" * 107)
    print(header)
    print("-" * 107)

    for item in history:
        date = item.get("date", "N/A")[:19]
        model = item.get("model", "N/A")[:24]
        endpoint = item.get("endpoint", "N/A")[:29]
        ttft = f"{item.get('ttft_ms', 0):.0f}ms"
        tps = f"{item.get('tps', 0):.1f}"
        mem = f"{item.get('memory_mb', 0):.0f}MB"
        print(f"{date:<20} {model:<25} {endpoint:<30} {ttft:<10} {tps:<10} {mem:<12}")


def _print_history_csv(history):
    """Print history as CSV."""
    print("date,model,endpoint,ttft_ms,tps,memory_mb,total_tokens,rounds")
    for item in history:
        print(f"{item.get('date','')},{item.get('model','')},{item.get('endpoint','')},"
              f"{item.get('ttft_ms',0):.1f},{item.get('tps',0):.1f},"
              f"{item.get('memory_mb',0):.1f},{item.get('total_tokens',0)},"
              f"{item.get('rounds',0)}")
