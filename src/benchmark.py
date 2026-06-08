#!/usr/bin/env python3
"""
Benchmark Runner Module
评测执行模块 - 核心评测逻辑
"""

import time
import json
import statistics
import threading
import urllib.request
import urllib.error
import ssl
import os
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed


class BenchmarkResult:
    """Single benchmark result container."""

    def __init__(self):
        self.model = ""
        self.endpoint = ""
        self.prompt = ""
        self.round = 0
        self.ttft_ms = 0.0          # Time To First Token
        self.tps = 0.0              # Tokens Per Second
        self.total_tokens = 0
        self.latency_ms = 0.0       # Total latency
        self.memory_mb = 0.0        # Memory usage during request
        self.success = False
        self.error = ""
        self.timestamp = ""

    def to_dict(self):
        """Convert to dictionary."""
        return {
            "model": self.model,
            "endpoint": self.endpoint,
            "prompt_length": len(self.prompt),
            "round": self.round,
            "ttft_ms": round(self.ttft_ms, 2),
            "tps": round(self.tps, 2),
            "total_tokens": self.total_tokens,
            "latency_ms": round(self.latency_ms, 2),
            "memory_mb": round(self.memory_mb, 2),
            "success": self.success,
            "error": self.error,
            "timestamp": self.timestamp,
        }


class BenchmarkSummary:
    """Aggregated benchmark summary."""

    def __init__(self):
        self.model = ""
        self.endpoint = ""
        self.total_rounds = 0
        self.successful_rounds = 0
        self.failed_rounds = 0
        self.avg_ttft_ms = 0.0
        self.min_ttft_ms = 0.0
        self.max_ttft_ms = 0.0
        self.avg_tps = 0.0
        self.min_tps = 0.0
        self.max_tps = 0.0
        self.avg_latency_ms = 0.0
        self.avg_total_tokens = 0
        self.avg_memory_mb = 0.0
        self.p50_ttft_ms = 0.0
        self.p95_ttft_ms = 0.0
        self.p99_ttft_ms = 0.0
        self.p50_tps = 0.0
        self.p95_tps = 0.0
        self.results = []
        self.timestamp = ""

    def to_dict(self):
        """Convert to dictionary."""
        return {
            "model": self.model,
            "endpoint": self.endpoint,
            "total_rounds": self.total_rounds,
            "successful_rounds": self.successful_rounds,
            "failed_rounds": self.failed_rounds,
            "avg_ttft_ms": round(self.avg_ttft_ms, 2),
            "min_ttft_ms": round(self.min_ttft_ms, 2),
            "max_ttft_ms": round(self.max_ttft_ms, 2),
            "p50_ttft_ms": round(self.p50_ttft_ms, 2),
            "p95_ttft_ms": round(self.p95_ttft_ms, 2),
            "p99_ttft_ms": round(self.p99_ttft_ms, 2),
            "avg_tps": round(self.avg_tps, 2),
            "min_tps": round(self.min_tps, 2),
            "max_tps": round(self.max_tps, 2),
            "p50_tps": round(self.p50_tps, 2),
            "p95_tps": round(self.p95_tps, 2),
            "avg_latency_ms": round(self.avg_latency_ms, 2),
            "avg_total_tokens": self.avg_total_tokens,
            "avg_memory_mb": round(self.avg_memory_mb, 2),
            "success_rate": f"{(self.successful_rounds / max(self.total_rounds, 1)) * 100:.1f}%",
            "timestamp": self.timestamp,
            "details": [r.to_dict() for r in self.results],
        }


class BenchmarkRunner:
    """LLM performance benchmark runner."""

    # Default OpenAI-compatible API endpoints
    DEFAULT_ENDPOINTS = {
        "ollama": "http://localhost:11434",
        "lmstudio": "http://localhost:1234",
        "vllm": "http://localhost:8000",
        "textgen": "http://localhost:5000",
    }

    def __init__(self, endpoint=None, model=None, api_key=None,
                 max_tokens=256, timeout=60, parallel=1):
        self.endpoint = endpoint or self.DEFAULT_ENDPOINTS.get("ollama")
        self.model = model or "default"
        self.api_key = api_key or ""
        self.max_tokens = max_tokens
        self.timeout = timeout
        self.parallel = max(1, parallel)
        self._stop_event = threading.Event()

    def run(self, prompts, rounds=5, compare=None):
        """Run benchmark with given prompts."""
        summaries = []

        if compare:
            # Compare mode: run against multiple endpoints
            for item in compare:
                if ":" in item:
                    name, url = item.split(":", 1)
                else:
                    name, url = item, item

                runner = BenchmarkRunner(
                    endpoint=url, model=self.model, api_key=self.api_key,
                    max_tokens=self.max_tokens, timeout=self.timeout,
                    parallel=self.parallel,
                )
                summary = runner._run_single(prompts, rounds, name)
                summaries.append(summary)
        else:
            summary = self._run_single(prompts, rounds)
            summaries.append(summary)

        return summaries

    def _run_single(self, prompts, rounds, label=None):
        """Run benchmark against a single endpoint."""
        summary = BenchmarkSummary()
        summary.model = self.model
        summary.endpoint = label or self.endpoint
        summary.total_rounds = len(prompts) * rounds
        summary.timestamp = datetime.now().isoformat()

        print(f"\n🎯 Benchmarking: {summary.endpoint}")
        print(f"   Model: {self.model}")
        print(f"   Prompts: {len(prompts)} × {rounds} rounds = {summary.total_rounds} total")
        print(f"   Max tokens: {self.max_tokens}")
        print()

        for prompt_idx, prompt in enumerate(prompts):
            for round_idx in range(rounds):
                if self._stop_event.is_set():
                    break

                result = self._run_single_request(prompt, prompt_idx * rounds + round_idx + 1)
                summary.results.append(result)

                if result.success:
                    summary.successful_rounds += 1
                    status = "✅"
                else:
                    summary.failed_rounds += 1
                    status = "❌"

                progress = (prompt_idx * rounds + round_idx + 1) / summary.total_rounds * 100
                print(f"  {status} [{progress:5.1f}%] "
                      f"Round {prompt_idx * rounds + round_idx + 1}/{summary.total_rounds} | "
                      f"TTFT: {result.ttft_ms:.0f}ms | "
                      f"TPS: {result.tps:.1f} | "
                      f"Tokens: {result.total_tokens} | "
                      f"Latency: {result.latency_ms:.0f}ms")

        # Calculate aggregates
        self._calculate_summary(summary)
        return summary

    def _run_single_request(self, prompt, round_num):
        """Execute a single benchmark request."""
        result = BenchmarkResult()
        result.model = self.model
        result.endpoint = self.endpoint
        result.prompt = prompt
        result.round = round_num
        result.timestamp = datetime.now().isoformat()

        mem_before = self._get_process_memory_mb()

        try:
            start_time = time.perf_counter()

            # Build request payload (OpenAI-compatible format)
            payload = json.dumps({
                "model": self.model,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": self.max_tokens,
                "stream": True,
            }).encode("utf-8")

            headers = {"Content-Type": "application/json"}
            if self.api_key:
                headers["Authorization"] = f"Bearer {self.api_key}"

            # Create SSL context that doesn't verify (for local endpoints)
            ctx = ssl.create_default_context()
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE

            req = urllib.request.Request(
                f"{self.endpoint}/v1/chat/completions",
                data=payload, headers=headers, method="POST"
            )

            first_token_time = None
            total_content = ""
            token_count = 0

            with urllib.request.urlopen(req, timeout=self.timeout, context=ctx) as resp:
                while True:
                    chunk = resp.read(1)
                    if not chunk:
                        break

                    if first_token_time is None:
                        first_token_time = time.perf_counter()

                    # Parse SSE format
                    try:
                        decoded = chunk.decode("utf-8", errors="ignore")
                        if decoded.strip().startswith("data: "):
                            data_str = decoded.strip()[6:]
                            if data_str == "[DONE]":
                                break
                            try:
                                data = json.loads(data_str)
                                delta = data.get("choices", [{}])[0].get("delta", {})
                                content = delta.get("content", "")
                                if content:
                                    total_content += content
                                    token_count += 1
                            except json.JSONDecodeError:
                                pass
                    except Exception:
                        pass

            end_time = time.perf_counter()

            if first_token_time:
                result.ttft_ms = (first_token_time - start_time) * 1000
                generation_time = end_time - first_token_time
                if generation_time > 0 and token_count > 0:
                    result.tps = token_count / generation_time

            result.total_tokens = token_count
            result.latency_ms = (end_time - start_time) * 1000
            result.success = True

        except urllib.error.URLError as e:
            result.error = f"Connection error: {e.reason}"
            result.success = False
        except Exception as e:
            result.error = str(e)[:200]
            result.success = False

        mem_after = self._get_process_memory_mb()
        result.memory_mb = max(0, mem_after - mem_before)

        return result

    def _calculate_summary(self, summary):
        """Calculate aggregate statistics from results."""
        successful = [r for r in summary.results if r.success]

        if not successful:
            return

        ttft_values = [r.ttft_ms for r in successful]
        tps_values = [r.tps for r in successful]
        latency_values = [r.latency_ms for r in successful]
        token_values = [r.total_tokens for r in successful]
        memory_values = [r.memory_mb for r in successful]

        summary.avg_ttft_ms = statistics.mean(ttft_values)
        summary.min_ttft_ms = min(ttft_values)
        summary.max_ttft_ms = max(ttft_values)
        summary.avg_tps = statistics.mean(tps_values)
        summary.min_tps = min(tps_values)
        summary.max_tps = max(tps_values)
        summary.avg_latency_ms = statistics.mean(latency_values)
        summary.avg_total_tokens = statistics.mean(token_values)
        summary.avg_memory_mb = statistics.mean(memory_values)

        # Percentiles
        sorted_ttft = sorted(ttft_values)
        sorted_tps = sorted(tps_values)

        summary.p50_ttft_ms = self._percentile(sorted_ttft, 50)
        summary.p95_ttft_ms = self._percentile(sorted_ttft, 95)
        summary.p99_ttft_ms = self._percentile(sorted_ttft, 99)
        summary.p50_tps = self._percentile(sorted_tps, 50)
        summary.p95_tps = self._percentile(sorted_tps, 95)

    @staticmethod
    def _percentile(sorted_data, percentile):
        """Calculate percentile from sorted data."""
        if not sorted_data:
            return 0.0
        k = (len(sorted_data) - 1) * percentile / 100
        f = int(k)
        c = f + 1
        if c >= len(sorted_data):
            return sorted_data[f]
        return sorted_data[f] + (k - f) * (sorted_data[c] - sorted_data[f])

    @staticmethod
    def _get_process_memory_mb():
        """Get current process memory usage in MB."""
        try:
            if platform.system() == "Linux":
                with open(f"/proc/{os.getpid()}/status", "r") as f:
                    for line in f:
                        if line.startswith("VmRSS:"):
                            return int(line.split()[1]) / 1024
            elif platform.system() == "Darwin":
                import resource
                return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
        except Exception:
            pass
        return 0.0

    def stop(self):
        """Signal the runner to stop."""
        self._stop_event.set()


# Need platform import
import platform
