#!/usr/bin/env python3
"""
Report Generator Module
报告生成模块 - 多格式报告输出
"""

import json
import os
import csv
import io
from datetime import datetime


class ReportGenerator:
    """Generate benchmark reports in multiple formats."""

    HISTORY_DIR = os.path.expanduser("~/.llmbench")
    HISTORY_FILE = os.path.join(HISTORY_DIR, "history.json")

    def __init__(self, summaries, hw_info):
        self.summaries = summaries or []
        self.hw_info = hw_info

    def generate(self, format="table"):
        """Generate report in specified format."""
        if format == "json":
            return self._generate_json()
        elif format == "csv":
            return self._generate_csv()
        elif format == "markdown":
            return self._generate_markdown()
        else:
            return self._generate_table()

    def _generate_table(self):
        """Generate formatted table output."""
        lines = []
        lines.append("\n" + "=" * 80)
        lines.append("  📊 LLMBench-CLI - Benchmark Results")
        lines.append("  📊 LLMBench-CLI - 评测结果报告")
        lines.append("=" * 80)

        if self.hw_info:
            lines.append(f"\n🖥️  Hardware: {self.hw_info.os_name} {self.hw_info.os_version} | "
                        f"{self.hw_info.cpu_name} | "
                        f"{self.hw_info.cpu_cores}C/{self.hw_info.cpu_threads}T | "
                        f"RAM: {self.hw_info.ram_total_gb:.1f}GB")
            if self.hw_info.gpu_name:
                lines.append(f"🎮  GPU: {self.hw_info.gpu_name} | VRAM: {self.hw_info.gpu_vram_gb:.1f}GB")

        for summary in self.summaries:
            lines.append(f"\n{'─' * 80}")
            lines.append(f"  🎯 Endpoint: {summary.endpoint}")
            lines.append(f"  🤖 Model:    {summary.model}")
            lines.append(f"  📅 Time:     {summary.timestamp}")
            lines.append(f"  📊 Rounds:   {summary.successful_rounds}/{summary.total_rounds} successful "
                        f"({summary.successful_rounds / max(summary.total_rounds, 1) * 100:.0f}%)")
            lines.append(f"{'─' * 80}")

            if summary.successful_rounds == 0:
                lines.append("  ❌ All rounds failed!")
                for r in summary.results:
                    if not r.success:
                        lines.append(f"     Error: {r.error}")
                continue

            # Performance metrics
            lines.append(f"\n  ⚡ Performance Metrics:")
            lines.append(f"  ┌─────────────────┬─────────────┬─────────────┬─────────────┐")
            lines.append(f"  │ Metric          │ Avg         │ Min         │ Max         │")
            lines.append(f"  ├─────────────────┼─────────────┼─────────────┼─────────────┤")
            lines.append(f"  │ TTFT (ms)       │ {summary.avg_ttft_ms:>9.1f}  │ {summary.min_ttft_ms:>9.1f}  │ {summary.max_ttft_ms:>9.1f}  │")
            lines.append(f"  │ TPS             │ {summary.avg_tps:>9.1f}  │ {summary.min_tps:>9.1f}  │ {summary.max_tps:>9.1f}  │")
            lines.append(f"  │ Latency (ms)    │ {summary.avg_latency_ms:>9.1f}  │     -       │     -       │")
            lines.append(f"  │ Tokens          │ {summary.avg_total_tokens:>9.0f}  │     -       │     -       │")
            lines.append(f"  │ Memory (MB)     │ {summary.avg_memory_mb:>9.1f}  │     -       │     -       │")
            lines.append(f"  └─────────────────┴─────────────┴─────────────┴─────────────┘")

            # Percentile metrics
            lines.append(f"\n  📈 Percentile Analysis:")
            lines.append(f"  ┌─────────────────┬─────────────┬─────────────┬─────────────┐")
            lines.append(f"  │ Metric          │ P50         │ P95         │ P99         │")
            lines.append(f"  ├─────────────────┼─────────────┼─────────────┼─────────────┤")
            lines.append(f"  │ TTFT (ms)       │ {summary.p50_ttft_ms:>9.1f}  │ {summary.p95_ttft_ms:>9.1f}  │ {summary.p99_ttft_ms:>9.1f}  │")
            lines.append(f"  │ TPS             │ {summary.p50_tps:>9.1f}  │ {summary.p95_tps:>9.1f}  │     -       │")
            lines.append(f"  └─────────────────┴─────────────┴─────────────┴─────────────┘")

            # Score rating
            lines.append(f"\n  🏆 Performance Rating:")
            score = self._calculate_score(summary)
            lines.append(f"     Overall Score: {score}/100")
            lines.append(f"     Rating: {self._score_label(score)}")

        lines.append(f"\n{'=' * 80}")
        lines.append("  🚀 LLMBench-CLI v1.0.0 | Zero Dependencies · Cross-Platform")
        lines.append("=" * 80 + "\n")

        return "\n".join(lines)

    def _generate_json(self):
        """Generate JSON report."""
        data = {
            "tool": "LLMBench-CLI",
            "version": "1.0.0",
            "generated_at": datetime.now().isoformat(),
            "hardware": self.hw_info.to_dict() if self.hw_info else None,
            "benchmarks": [s.to_dict() for s in self.summaries],
        }
        return json.dumps(data, indent=2, ensure_ascii=False)

    def _generate_csv(self):
        """Generate CSV report."""
        output = io.StringIO()
        writer = csv.writer(output)

        writer.writerow([
            "Endpoint", "Model", "Round", "Success", "TTFT(ms)",
            "TPS", "TotalTokens", "Latency(ms)", "Memory(MB)", "Error"
        ])

        for summary in self.summaries:
            for r in summary.results:
                writer.writerow([
                    r.endpoint, r.model, r.round, r.success,
                    f"{r.ttft_ms:.2f}", f"{r.tps:.2f}", r.total_tokens,
                    f"{r.latency_ms:.2f}", f"{r.memory_mb:.2f}", r.error
                ])

        return output.getvalue()

    def _generate_markdown(self):
        """Generate Markdown report."""
        lines = []
        lines.append("# 📊 LLMBench-CLI Benchmark Report")
        lines.append("")
        lines.append(f"> Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("")

        if self.hw_info:
            lines.append("## 🖥️ Hardware Environment")
            lines.append("")
            lines.append(f"| Component | Details |")
            lines.append(f"|-----------|---------|")
            lines.append(f"| OS | {self.hw_info.os_name} {self.hw_info.os_version} |")
            lines.append(f"| Architecture | {self.hw_info.arch} |")
            lines.append(f"| CPU | {self.hw_info.cpu_name} |")
            lines.append(f"| Cores/Threads | {self.hw_info.cpu_cores}C / {self.hw_info.cpu_threads}T |")
            lines.append(f"| RAM | {self.hw_info.ram_total_gb:.1f} GB |")
            if self.hw_info.gpu_name:
                lines.append(f"| GPU | {self.hw_info.gpu_name} |")
                lines.append(f"| VRAM | {self.hw_info.gpu_vram_gb:.1f} GB |")
            lines.append("")

        for summary in self.summaries:
            lines.append(f"## 🎯 {summary.endpoint}")
            lines.append("")
            lines.append(f"- **Model**: {summary.model}")
            lines.append(f"- **Rounds**: {summary.successful_rounds}/{summary.total_rounds} successful")
            lines.append(f"- **Timestamp**: {summary.timestamp}")
            lines.append("")

            if summary.successful_rounds > 0:
                lines.append("### ⚡ Performance Metrics")
                lines.append("")
                lines.append("| Metric | Avg | Min | Max | P50 | P95 |")
                lines.append("|--------|-----|-----|-----|-----|-----|")
                lines.append(f"| TTFT (ms) | {summary.avg_ttft_ms:.1f} | {summary.min_ttft_ms:.1f} | {summary.max_ttft_ms:.1f} | {summary.p50_ttft_ms:.1f} | {summary.p95_ttft_ms:.1f} |")
                lines.append(f"| TPS | {summary.avg_tps:.1f} | {summary.min_tps:.1f} | {summary.max_tps:.1f} | {summary.p50_tps:.1f} | {summary.p95_tps:.1f} |")
                lines.append(f"| Latency (ms) | {summary.avg_latency_ms:.1f} | - | - | - | - |")
                lines.append(f"| Memory (MB) | {summary.avg_memory_mb:.1f} | - | - | - | - |")
                lines.append("")

                score = self._calculate_score(summary)
                lines.append(f"### 🏆 Score: **{score}/100** — {self._score_label(score)}")
                lines.append("")

        lines.append("---")
        lines.append("*Generated by [LLMBench-CLI](https://github.com/gitstq/LLMBench-CLI) v1.0.0*")

        return "\n".join(lines)

    def save_history(self):
        """Save benchmark results to history file."""
        os.makedirs(self.HISTORY_DIR, exist_ok=True)

        history = self.load_history(limit=None)

        for summary in self.summaries:
            entry = {
                "date": summary.timestamp,
                "model": summary.model,
                "endpoint": summary.endpoint,
                "total_rounds": summary.total_rounds,
                "successful_rounds": summary.successful_rounds,
                "ttft_ms": summary.avg_ttft_ms,
                "tps": summary.avg_tps,
                "latency_ms": summary.avg_latency_ms,
                "total_tokens": summary.avg_total_tokens,
                "memory_mb": summary.avg_memory_mb,
                "score": self._calculate_score(summary),
            }
            history.append(entry)

        # Keep last 100 entries
        history = history[-100:]

        with open(self.HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(history, f, indent=2, ensure_ascii=False)

    def load_history(self, limit=10):
        """Load benchmark history."""
        if not os.path.exists(self.HISTORY_FILE):
            return []

        try:
            with open(self.HISTORY_FILE, "r", encoding="utf-8") as f:
                history = json.load(f)
            if limit:
                return history[-limit:]
            return history
        except (json.JSONDecodeError, IOError):
            return []

    def export_history(self, history, format="json"):
        """Export history in specified format."""
        if format == "json":
            return json.dumps(history, indent=2, ensure_ascii=False)
        elif format == "csv":
            output = io.StringIO()
            writer = csv.writer(output)
            writer.writerow(["date", "model", "endpoint", "ttft_ms", "tps",
                           "latency_ms", "total_tokens", "memory_mb", "score"])
            for item in history:
                writer.writerow([
                    item.get("date", ""), item.get("model", ""),
                    item.get("endpoint", ""), item.get("ttft_ms", 0),
                    item.get("tps", 0), item.get("latency_ms", 0),
                    item.get("total_tokens", 0), item.get("memory_mb", 0),
                    item.get("score", 0),
                ])
            return output.getvalue()
        elif format == "markdown":
            lines = ["# 📊 LLMBench-CLI History", ""]
            lines.append("| Date | Model | Endpoint | TTFT(ms) | TPS | Score |")
            lines.append("|------|-------|----------|----------|-----|-------|")
            for item in history:
                lines.append(f"| {item.get('date','')[:19]} | {item.get('model','')} | "
                           f"{item.get('endpoint','')} | {item.get('ttft_ms',0):.1f} | "
                           f"{item.get('tps',0):.1f} | {item.get('score',0)} |")
            return "\n".join(lines)
        elif format == "html":
            lines = ["<!DOCTYPE html>", "<html><head><meta charset='utf-8'>",
                    "<title>LLMBench History</title>",
                    "<style>body{font-family:monospace;padding:20px}table{border-collapse:collapse;width:100%}th,td{border:1px solid #ddd;padding:8px;text-align:left}th{background:#4a90d9;color:white}tr:nth-child(even){background:#f2f2f2}</style>",
                    "</head><body>",
                    "<h1>📊 LLMBench-CLI History</h1>",
                    "<table><tr><th>Date</th><th>Model</th><th>Endpoint</th><th>TTFT(ms)</th><th>TPS</th><th>Score</th></tr>"]
            for item in history:
                lines.append(f"<tr><td>{item.get('date','')[:19]}</td><td>{item.get('model','')}</td>"
                           f"<td>{item.get('endpoint','')}</td><td>{item.get('ttft_ms',0):.1f}</td>"
                           f"<td>{item.get('tps',0):.1f}</td><td>{item.get('score',0)}</td></tr>")
            lines.append("</table></body></html>")
            return "\n".join(lines)

        return ""

    @staticmethod
    def _calculate_score(summary):
        """Calculate overall performance score (0-100)."""
        if summary.successful_rounds == 0:
            return 0

        # Score based on TTFT (lower is better)
        ttft_score = max(0, 100 - summary.avg_ttft_ms / 10)

        # Score based on TPS (higher is better)
        tps_score = min(100, summary.avg_tps * 10)

        # Success rate bonus
        success_rate = summary.successful_rounds / max(summary.total_rounds, 1)
        reliability_score = success_rate * 100

        # Weighted average
        return int(ttft_score * 0.35 + tps_score * 0.35 + reliability_score * 0.3)

    @staticmethod
    def _score_label(score):
        """Return label for score."""
        if score >= 90:
            return "🏆 Excellent"
        elif score >= 75:
            return "🥇 Great"
        elif score >= 60:
            return "🥈 Good"
        elif score >= 40:
            return "🥉 Fair"
        else:
            return "⚠️ Needs Improvement"
