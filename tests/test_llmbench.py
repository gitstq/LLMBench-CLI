#!/usr/bin/env python3
"""
Tests for LLMBench-CLI
"""

import sys
import os
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from benchmark import BenchmarkResult, BenchmarkSummary, BenchmarkRunner
from hardware import HardwareInfo, HardwareDetector
from reporter import ReportGenerator


class TestBenchmarkResult(unittest.TestCase):
    """Test BenchmarkResult class."""

    def test_init_defaults(self):
        result = BenchmarkResult()
        self.assertFalse(result.success)
        self.assertEqual(result.ttft_ms, 0.0)
        self.assertEqual(result.tps, 0.0)
        self.assertEqual(result.total_tokens, 0)

    def test_to_dict(self):
        result = BenchmarkResult()
        result.model = "test-model"
        result.endpoint = "http://localhost:11434"
        result.ttft_ms = 100.5
        result.tps = 25.3
        result.total_tokens = 128
        result.success = True

        d = result.to_dict()
        self.assertEqual(d["model"], "test-model")
        self.assertEqual(d["ttft_ms"], 100.5)
        self.assertTrue(d["success"])


class TestBenchmarkSummary(unittest.TestCase):
    """Test BenchmarkSummary class."""

    def test_init_defaults(self):
        summary = BenchmarkSummary()
        self.assertEqual(summary.total_rounds, 0)
        self.assertEqual(summary.successful_rounds, 0)

    def test_to_dict(self):
        summary = BenchmarkSummary()
        summary.model = "test"
        summary.endpoint = "http://test"
        summary.avg_ttft_ms = 50.0
        summary.avg_tps = 30.0

        d = summary.to_dict()
        self.assertIn("model", d)
        self.assertIn("avg_ttft_ms", d)


class TestHardwareInfo(unittest.TestCase):
    """Test HardwareInfo class."""

    def test_init(self):
        info = HardwareInfo()
        self.assertEqual(info.cpu_cores, 0)
        self.assertEqual(info.ram_total_gb, 0.0)

    def test_to_dict(self):
        info = HardwareInfo()
        info.os_name = "Linux"
        info.cpu_name = "Test CPU"
        info.cpu_cores = 8
        info.ram_total_gb = 16.0

        d = info.to_dict()
        self.assertIn("Linux", d["os"])
        self.assertEqual(d["cpu"]["cores"], 8)
        self.assertEqual(d["ram"]["total_gb"], 16.0)


class TestHardwareDetector(unittest.TestCase):
    """Test HardwareDetector class."""

    def test_detect_returns_hardware_info(self):
        info = HardwareDetector.detect()
        self.assertIsInstance(info, HardwareInfo)
        self.assertTrue(len(info.os_name) > 0)
        self.assertTrue(info.cpu_cores > 0)
        self.assertTrue(info.ram_total_gb > 0)
        self.assertTrue(len(info.python_version) > 0)

    def test_detect_timestamp(self):
        info = HardwareDetector.detect()
        self.assertTrue(len(info.timestamp) > 0)


class TestReportGenerator(unittest.TestCase):
    """Test ReportGenerator class."""

    def setUp(self):
        self.summary = BenchmarkSummary()
        self.summary.model = "test-model"
        self.summary.endpoint = "http://localhost:11434"
        self.summary.total_rounds = 3
        self.summary.successful_rounds = 3
        self.summary.avg_ttft_ms = 85.5
        self.summary.min_ttft_ms = 70.0
        self.summary.max_ttft_ms = 110.0
        self.summary.p50_ttft_ms = 82.0
        self.summary.p95_ttft_ms = 105.0
        self.summary.p99_ttft_ms = 109.0
        self.summary.avg_tps = 28.3
        self.summary.min_tps = 22.0
        self.summary.max_tps = 35.0
        self.summary.p50_tps = 27.0
        self.summary.p95_tps = 34.0
        self.summary.avg_latency_ms = 450.0
        self.summary.avg_total_tokens = 200
        self.summary.avg_memory_mb = 15.5
        self.summary.timestamp = "2025-06-08T12:00:00"

        self.hw_info = HardwareInfo()
        self.hw_info.os_name = "Linux"
        self.hw_info.os_version = "6.1.0"
        self.hw_info.arch = "x86_64"
        self.hw_info.cpu_name = "Intel Core i7-12700K"
        self.hw_info.cpu_cores = 12
        self.hw_info.cpu_threads = 20
        self.hw_info.ram_total_gb = 32.0
        self.hw_info.gpu_name = "NVIDIA RTX 4070"
        self.hw_info.gpu_vram_gb = 12.0

    def test_generate_table(self):
        reporter = ReportGenerator([self.summary], self.hw_info)
        output = reporter.generate(format="table")
        self.assertIn("LLMBench-CLI", output)
        self.assertIn("test-model", output)
        self.assertIn("85.5", output)
        self.assertIn("28.3", output)

    def test_generate_json(self):
        reporter = ReportGenerator([self.summary], self.hw_info)
        output = reporter.generate(format="json")
        import json
        data = json.loads(output)
        self.assertEqual(data["tool"], "LLMBench-CLI")
        self.assertEqual(len(data["benchmarks"]), 1)

    def test_generate_csv(self):
        reporter = ReportGenerator([self.summary], self.hw_info)
        output = reporter.generate(format="csv")
        self.assertIn("Endpoint", output)
        self.assertIn("TTFT(ms)", output)

    def test_generate_markdown(self):
        reporter = ReportGenerator([self.summary], self.hw_info)
        output = reporter.generate(format="markdown")
        self.assertIn("# 📊", output)
        self.assertIn("test-model", output)

    def test_score_calculation(self):
        score = ReportGenerator._calculate_score(self.summary)
        self.assertTrue(0 <= score <= 100)

    def test_score_label(self):
        self.assertIn("Excellent", ReportGenerator._score_label(95))
        self.assertIn("Great", ReportGenerator._score_label(80))
        self.assertIn("Good", ReportGenerator._score_label(65))
        self.assertIn("Fair", ReportGenerator._score_label(45))
        self.assertIn("Needs", ReportGenerator._score_label(20))


class TestPercentile(unittest.TestCase):
    """Test percentile calculation."""

    def test_percentile_basic(self):
        data = sorted([10, 20, 30, 40, 50, 60, 70, 80, 90, 100])
        p50 = BenchmarkRunner._percentile(data, 50)
        self.assertAlmostEqual(p50, 55, delta=1)

    def test_percentile_empty(self):
        p50 = BenchmarkRunner._percentile([], 50)
        self.assertEqual(p50, 0.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
