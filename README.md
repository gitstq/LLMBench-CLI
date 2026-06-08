# 🚀 LLMBench-CLI

**[简体中文](#简体中文) · [繁體中文](#繁體中文) · [English](#english)**

---

<a id="简体中文"></a>

# 🎉 项目介绍

**LLMBench-CLI** 是一款轻量级终端LLM硬件性能智能评测引擎，专为AI开发者和LLM用户设计。

### 🔥 解决的核心痛点

- **选型困难**：面对众多本地LLM模型，不知道哪个在自己的硬件上跑得最好？
- **缺乏量化**：没有简单工具能精确测量LLM的推理延迟、吞吐量和资源占用
- **对比繁琐**：不同推理框架（Ollama、LM Studio、vLLM）之间难以快速对比性能

### ✨ 自研差异化亮点

- **零依赖纯Python** — 仅使用标准库，无需安装任何第三方包，开箱即用
- **多维度评测** — 不仅测速度，还测首Token延迟(TTFT)、吞吐量(TPS)、内存占用、百分位分析
- **跨平台硬件指纹** — 自动检测CPU/GPU/RAM信息，关联评测结果
- **多端点对比** — 一键对比多个LLM服务的性能差异

---

# ✨ 核心特性

| 特性 | 说明 |
|------|------|
| ⚡ **多维度性能评测** | TTFT、TPS、延迟、内存占用、百分位分析(P50/P95/P99) |
| 🖥️ **跨平台硬件检测** | 自动识别CPU、GPU、RAM，支持Windows/macOS/Linux |
| 🔌 **OpenAI兼容** | 支持Ollama、LM Studio、vLLM、TextGen等主流推理框架 |
| 📊 **TUI可视化仪表盘** | 实时展示评测进度，直观美观 |
| 📄 **多格式报告** | 表格、JSON、CSV、Markdown、HTML五种输出格式 |
| 📈 **历史追踪** | 自动保存评测历史，支持趋势分析和导出 |
| ⚖️ **多端点对比** | 一条命令对比多个LLM服务的性能 |
| 🏆 **智能评分** | 综合评分系统，快速判断性能等级 |
| 📦 **零依赖** | 纯Python标准库实现，无需安装任何第三方包 |
| 🌍 **跨平台** | Windows、macOS、Linux全兼容 |

---

# 🚀 快速开始

## 环境要求

- **Python 3.8+** （无需任何第三方依赖）
- **LLM推理服务**（以下任一）：
  - [Ollama](https://ollama.ai)（推荐）
  - [LM Studio](https://lmstudio.ai)
  - [vLLM](https://github.com/vllm-project/vllm)
  - 任何OpenAI兼容API

## 安装

```bash
# 克隆仓库
git clone https://github.com/gitstq/LLMBench-CLI.git
cd LLMBench-CLI

# 无需安装依赖，直接运行！
python llmbench.py --version
```

## 快速使用

```bash
# 1. 检测硬件信息
python llmbench.py hw

# 2. 运行基础评测（连接本地Ollama）
python llmbench.py bench --endpoint http://localhost:11434 --model llama3

# 3. 指定轮数和Token数
python llmbench.py bench -e http://localhost:11434 -m qwen2 -r 10 -t 512

# 4. 使用自定义Prompt
python llmbench.py bench -e http://localhost:11434 -m llama3 -p "解释量子计算的基本原理"

# 5. 从文件读取Prompt
python llmbench.py bench -e http://localhost:11434 -m llama3 -f prompts.txt

# 6. 多端点对比
python llmbench.py bench -m llama3 --compare "ollama:http://localhost:11434" "lmstudio:http://localhost:1234"

# 7. 输出为JSON格式
python llmbench.py bench -e http://localhost:11434 -m llama3 -F json -o result.json

# 8. 查看评测历史
python llmbench.py history

# 9. 导出历史为CSV
python llmbench.py export -F csv -o benchmark_history.csv
```

---

# 📖 详细使用指南

## 命令一览

| 命令 | 别名 | 说明 |
|------|------|------|
| `bench` | `run` | 运行LLM性能评测 |
| `hw` | `hardware` | 检测并显示硬件信息 |
| `history` | - | 查看评测历史记录 |
| `export` | - | 导出评测结果 |

## 完整参数说明

### bench 命令

```
python llmbench.py bench [OPTIONS]

OPTIONS:
  --model, -m        目标模型名称（如 llama3, qwen2, deepseek-coder）
  --endpoint, -e     LLM API端点URL（默认: http://localhost:11434）
  --api-key, -k      API密钥（如需认证）
  --rounds, -r       评测轮数（默认: 5）
  --prompt, -p       自定义测试Prompt
  --prompt-file, -f  从文件读取测试Prompt（每行一个）
  --max-tokens, -t   最大生成Token数（默认: 256）
  --format, -F       输出格式: table/json/csv/markdown（默认: table）
  --output, -o       输出文件路径
  --no-tui           禁用TUI仪表盘
  --parallel         并行请求数（默认: 1）
  --timeout          请求超时时间/秒（默认: 60）
  --compare          对比多个端点（格式: name:url）
```

## 典型使用场景

### 场景一：选型测试

你想知道哪个模型在你的电脑上跑得最快：

```bash
# 测试多个模型
python llmbench.py bench -e http://localhost:11434 -m llama3 -r 3
python llmbench.py bench -e http://localhost:11434 -m qwen2 -r 3
python llmbench.py bench -e http://localhost:11434 -m deepseek-coder -r 3

# 查看历史对比
python llmbench.py history
```

### 场景二：框架对比

对比不同推理框架的性能：

```bash
python llmbench.py bench -m llama3 --compare \
  "ollama:http://localhost:11434" \
  "lmstudio:http://localhost:1234" \
  "vllm:http://localhost:8000"
```

### 场景三：性能报告

生成详细的性能报告用于分享：

```bash
python llmbench.py bench -e http://localhost:11434 -m llama3 -r 10 -F markdown -o report.md
```

---

# 💡 设计思路与迭代规划

## 设计理念

1. **零依赖哲学** — 不让用户陷入依赖地狱，Python自带的标准库足够强大
2. **多维度评测** — 单一指标无法反映真实性能，需要TTFT+TPS+延迟+内存的综合评估
3. **开箱即用** — 一条命令完成评测，不需要复杂配置
4. **数据持久化** — 评测历史自动保存，支持长期追踪性能变化

## 技术选型

- **Python标准库** — urllib（HTTP请求）、json（数据序列化）、subprocess（系统调用）
- **OpenAI兼容协议** — 统一适配主流推理框架
- **SSE流式解析** — 精确测量首Token延迟

## 后续迭代计划

- [ ] 🔮 支持更多推理框架（TGI、llama.cpp server）
- [ ] 📊 可视化图表生成（终端ASCII图表）
- [ ] 🔄 持续集成模式（定时自动评测）
- [ ] 🌐 Web Dashboard（浏览器查看历史）
- [ ] 📱 模型推荐引擎（基于硬件自动推荐最佳模型）

---

# 📦 打包与部署

本项目为纯Python脚本工具，无需打包部署。直接克隆即可使用：

```bash
git clone https://github.com/gitstq/LLMBench-CLI.git
cd LLMBench-CLI
python llmbench.py [COMMAND]
```

### 可选：创建全局命令

```bash
# Linux/macOS
chmod +x llmbench.py
sudo ln -s $(pwd)/llmbench.py /usr/local/bin/llmbench

# 之后可直接使用
llmbench hw
llmbench bench -e http://localhost:11434 -m llama3
```

### 兼容环境

| 平台 | Python版本 | 状态 |
|------|-----------|------|
| Linux (x86_64/ARM64) | 3.8+ | ✅ 完全支持 |
| macOS (x86_64/Apple Silicon) | 3.8+ | ✅ 完全支持 |
| Windows (x86_64) | 3.8+ | ✅ 完全支持 |

---

# 🤝 贡献指南

欢迎贡献！请查看 [CONTRIBUTING.md](CONTRIBUTING.md) 了解详情。

1. Fork 本仓库
2. 创建特性分支：`git checkout -b feat/your-feature`
3. 提交更改：`git commit -m 'feat: add your feature'`
4. 推送分支：`git push origin feat/your-feature`
5. 提交 Pull Request

---

# 📄 开源协议

本项目基于 [MIT License](LICENSE) 开源。

---

<a id="繁體中文"></a>

# 🎉 專案介紹

**LLMBench-CLI** 是一款輕量級終端LLM硬體效能智慧評測引擎，專為AI開發者和LLM使用者設計。

### 🔥 解決的核心痛點

- **選型困難**：面對眾多本地LLM模型，不知道哪個在自己的硬體上跑得最好？
- **缺乏量化**：沒有簡單工具能精確測量LLM的推理延遲、吞吐量和資源佔用
- **對比繁瑣**：不同推理框架（Ollama、LM Studio、vLLM）之間難以快速對比效能

### ✨ 自研差異化亮點

- **零依賴純Python** — 僅使用標準庫，無需安裝任何第三方套件，開箱即用
- **多維度評測** — 不僅測速度，還測首Token延遲(TTFT)、吞吐量(TPS)、記憶體佔用、百分位分析
- **跨平台硬體指紋** — 自動檢測CPU/GPU/RAM資訊，關聯評測結果
- **多端點對比** — 一鍵對比多個LLM服務的效能差異

---

# ✨ 核心特性

| 特性 | 說明 |
|------|------|
| ⚡ **多維度效能評測** | TTFT、TPS、延遲、記憶體佔用、百分位分析(P50/P95/P99) |
| 🖥️ **跨平台硬體檢測** | 自動識別CPU、GPU、RAM，支援Windows/macOS/Linux |
| 🔌 **OpenAI相容** | 支援Ollama、LM Studio、vLLM、TextGen等主流推理框架 |
| 📊 **TUI視覺化儀表板** | 即時展示評測進度，直觀美觀 |
| 📄 **多格式報告** | 表格、JSON、CSV、Markdown、HTML五種輸出格式 |
| 📈 **歷史追蹤** | 自動儲存評測歷史，支援趨勢分析和匯出 |
| ⚖️ **多端點對比** | 一條命令對比多個LLM服務的效能 |
| 🏆 **智慧評分** | 綜合評分系統，快速判斷效能等級 |
| 📦 **零依賴** | 純Python標準庫實現，無需安裝任何第三方套件 |
| 🌍 **跨平台** | Windows、macOS、Linux全相容 |

---

# 🚀 快速開始

## 環境要求

- **Python 3.8+** （無需任何第三方依賴）
- **LLM推理服務**（以下任一）：
  - [Ollama](https://ollama.ai)（推薦）
  - [LM Studio](https://lmstudio.ai)
  - [vLLM](https://github.com/vllm-project/vllm)
  - 任何OpenAI相容API

## 安裝

```bash
# 克隆倉庫
git clone https://github.com/gitstq/LLMBench-CLI.git
cd LLMBench-CLI

# 無需安裝依賴，直接運行！
python llmbench.py --version
```

## 快速使用

```bash
# 1. 檢測硬體資訊
python llmbench.py hw

# 2. 執行基礎評測（連接本地Ollama）
python llmbench.py bench --endpoint http://localhost:11434 --model llama3

# 3. 指定輪數和Token數
python llmbench.py bench -e http://localhost:11434 -m qwen2 -r 10 -t 512

# 4. 多端點對比
python llmbench.py bench -m llama3 --compare "ollama:http://localhost:11434" "lmstudio:http://localhost:1234"

# 5. 輸出為JSON格式
python llmbench.py bench -e http://localhost:11434 -m llama3 -F json -o result.json

# 6. 查看評測歷史
python llmbench.py history
```

---

# 📖 詳細使用指南

## 命令一覽

| 命令 | 別名 | 說明 |
|------|------|------|
| `bench` | `run` | 執行LLM效能評測 |
| `hw` | `hardware` | 檢測並顯示硬體資訊 |
| `history` | - | 查看評測歷史記錄 |
| `export` | - | 匯出評測結果 |

## 典型使用場景

### 場景一：選型測試

```bash
python llmbench.py bench -e http://localhost:11434 -m llama3 -r 3
python llmbench.py bench -e http://localhost:11434 -m qwen2 -r 3
python llmbench.py history
```

### 場景二：框架對比

```bash
python llmbench.py bench -m llama3 --compare \
  "ollama:http://localhost:11434" \
  "lmstudio:http://localhost:1234" \
  "vllm:http://localhost:8000"
```

---

# 💡 設計思路與迭代規劃

## 設計理念

1. **零依賴哲學** — 不讓使用者陷入依賴地獄，Python自帶的標準庫足夠強大
2. **多維度評測** — 單一指標無法反映真實效能，需要TTFT+TPS+延遲+記憶體的綜合評估
3. **開箱即用** — 一條命令完成評測，不需要複雜配置

## 後續迭代計劃

- [ ] 🔮 支援更多推理框架（TGI、llama.cpp server）
- [ ] 📊 視覺化圖表生成（終端ASCII圖表）
- [ ] 🔄 持續整合模式（定時自動評測）
- [ ] 🌐 Web Dashboard（瀏覽器查看歷史）

---

# 📦 打包與部署

本專案為純Python腳本工具，無需打包部署。直接克隆即可使用：

```bash
git clone https://github.com/gitstq/LLMBench-CLI.git
cd LLMBench-CLI
python llmbench.py [COMMAND]
```

### 相容環境

| 平台 | Python版本 | 狀態 |
|------|-----------|------|
| Linux (x86_64/ARM64) | 3.8+ | ✅ 完全支援 |
| macOS (x86_64/Apple Silicon) | 3.8+ | ✅ 完全支援 |
| Windows (x86_64) | 3.8+ | ✅ 完全支援 |

---

# 🤝 貢獻指南

歡迎貢獻！請查看 [CONTRIBUTING.md](CONTRIBUTING.md) 了解詳情。

---

# 📄 開源協議

本專案基於 [MIT License](LICENSE) 開源。

---

<a id="english"></a>

# 🎉 Introduction

**LLMBench-CLI** is a lightweight terminal LLM hardware performance intelligent benchmark engine, designed for AI developers and LLM users.

### 🔥 Core Problems Solved

- **Model Selection** — Can't decide which LLM runs best on your hardware?
- **Lack of Quantification** — No simple tool to precisely measure LLM inference latency, throughput, and resource usage
- **Tedious Comparison** — Hard to quickly compare performance across different inference frameworks (Ollama, LM Studio, vLLM)

### ✨ Differentiation Highlights

- **Zero Dependencies** — Pure Python standard library only, no third-party packages needed
- **Multi-Dimensional Benchmarking** — Measures TTFT, TPS, latency, memory usage, and percentile analysis
- **Cross-Platform Hardware Fingerprinting** — Auto-detects CPU/GPU/RAM and correlates with benchmark results
- **Multi-Endpoint Comparison** — Compare multiple LLM services with a single command

---

# ✨ Core Features

| Feature | Description |
|---------|-------------|
| ⚡ **Multi-Dimensional Metrics** | TTFT, TPS, Latency, Memory, Percentiles (P50/P95/P99) |
| 🖥️ **Cross-Platform HW Detection** | Auto-detect CPU, GPU, RAM on Windows/macOS/Linux |
| 🔌 **OpenAI Compatible** | Supports Ollama, LM Studio, vLLM, TextGen and more |
| 📊 **TUI Dashboard** | Real-time benchmark progress visualization |
| 📄 **Multi-Format Reports** | Table, JSON, CSV, Markdown, HTML output formats |
| 📈 **History Tracking** | Auto-save benchmark history with trend analysis |
| ⚖️ **Multi-Endpoint Compare** | Compare multiple LLM services in one command |
| 🏆 **Smart Scoring** | Composite scoring system for quick performance grading |
| 📦 **Zero Dependencies** | Pure Python standard library, nothing to install |
| 🌍 **Cross-Platform** | Full support for Windows, macOS, Linux |

---

# 🚀 Quick Start

## Requirements

- **Python 3.8+** (no third-party dependencies required)
- **LLM Inference Service** (any of the following):
  - [Ollama](https://ollama.ai) (recommended)
  - [LM Studio](https://lmstudio.ai)
  - [vLLM](https://github.com/vllm-project/vllm)
  - Any OpenAI-compatible API

## Installation

```bash
# Clone the repository
git clone https://github.com/gitstq/LLMBench-CLI.git
cd LLMBench-CLI

# No dependencies to install — just run!
python llmbench.py --version
```

## Quick Usage

```bash
# 1. Detect hardware info
python llmbench.py hw

# 2. Run basic benchmark (connect to local Ollama)
python llmbench.py bench --endpoint http://localhost:11434 --model llama3

# 3. Specify rounds and token count
python llmbench.py bench -e http://localhost:11434 -m qwen2 -r 10 -t 512

# 4. Use custom prompt
python llmbench.py bench -e http://localhost:11434 -m llama3 -p "Explain quantum computing basics"

# 5. Read prompts from file
python llmbench.py bench -e http://localhost:11434 -m llama3 -f prompts.txt

# 6. Multi-endpoint comparison
python llmbench.py bench -m llama3 --compare "ollama:http://localhost:11434" "lmstudio:http://localhost:1234"

# 7. JSON output
python llmbench.py bench -e http://localhost:11434 -m llama3 -F json -o result.json

# 8. View benchmark history
python llmbench.py history

# 9. Export history as CSV
python llmbench.py export -F csv -o benchmark_history.csv
```

---

# 📖 Detailed Usage Guide

## Command Reference

| Command | Alias | Description |
|---------|-------|-------------|
| `bench` | `run` | Run LLM performance benchmark |
| `hw` | `hardware` | Detect and display hardware info |
| `history` | — | View benchmark history |
| `export` | — | Export benchmark results |

### bench Command Options

```
python llmbench.py bench [OPTIONS]

OPTIONS:
  --model, -m        Target model name (e.g., llama3, qwen2, deepseek-coder)
  --endpoint, -e     LLM API endpoint URL (default: http://localhost:11434)
  --api-key, -k      API key for authentication
  --rounds, -r       Number of benchmark rounds (default: 5)
  --prompt, -p       Custom test prompt
  --prompt-file, -f  Read prompts from file (one per line)
  --max-tokens, -t   Max tokens to generate (default: 256)
  --format, -F       Output format: table/json/csv/markdown (default: table)
  --output, -o       Output file path
  --no-tui           Disable TUI dashboard
  --parallel         Number of parallel requests (default: 1)
  --timeout          Request timeout in seconds (default: 60)
  --compare          Compare multiple endpoints (format: name:url)
```

## Typical Use Cases

### Case 1: Model Selection

```bash
python llmbench.py bench -e http://localhost:11434 -m llama3 -r 3
python llmbench.py bench -e http://localhost:11434 -m qwen2 -r 3
python llmbench.py history
```

### Case 2: Framework Comparison

```bash
python llmbench.py bench -m llama3 --compare \
  "ollama:http://localhost:11434" \
  "lmstudio:http://localhost:1234" \
  "vllm:http://localhost:8000"
```

### Case 3: Performance Report

```bash
python llmbench.py bench -e http://localhost:11434 -m llama3 -r 10 -F markdown -o report.md
```

---

# 💡 Design Philosophy & Roadmap

## Design Principles

1. **Zero Dependencies** — No dependency hell; Python's standard library is powerful enough
2. **Multi-Dimensional Evaluation** — Single metrics can't reflect real performance; need TTFT+TPS+Latency+Memory
3. **Ready to Use** — Complete benchmarks with a single command, no complex configuration
4. **Data Persistence** — Auto-save history for long-term performance tracking

## Tech Stack

- **Python Standard Library** — urllib (HTTP), json (serialization), subprocess (system calls)
- **OpenAI-Compatible Protocol** — Unified adapter for mainstream inference frameworks
- **SSE Stream Parsing** — Precise Time-To-First-Token measurement

## Roadmap

- [ ] 🔮 Support more frameworks (TGI, llama.cpp server)
- [ ] 📊 Visual chart generation (terminal ASCII charts)
- [ ] 🔄 CI mode (scheduled auto-benchmarking)
- [ ] 🌐 Web Dashboard (browser-based history viewer)
- [ ] 📱 Model recommendation engine (auto-recommend best model based on hardware)

---

# 📦 Packaging & Deployment

This is a pure Python script tool — no packaging needed. Just clone and run:

```bash
git clone https://github.com/gitstq/LLMBench-CLI.git
cd LLMBench-CLI
python llmbench.py [COMMAND]
```

### Optional: Create Global Command

```bash
# Linux/macOS
chmod +x llmbench.py
sudo ln -s $(pwd)/llmbench.py /usr/local/bin/llmbench

# Then use directly
llmbench hw
llmbench bench -e http://localhost:11434 -m llama3
```

### Compatible Environments

| Platform | Python Version | Status |
|----------|---------------|--------|
| Linux (x86_64/ARM64) | 3.8+ | ✅ Fully Supported |
| macOS (x86_64/Apple Silicon) | 3.8+ | ✅ Fully Supported |
| Windows (x86_64) | 3.8+ | ✅ Fully Supported |

---

# 🤝 Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for details.

1. Fork this repository
2. Create a feature branch: `git checkout -b feat/your-feature`
3. Commit your changes: `git commit -m 'feat: add your feature'`
4. Push to the branch: `git push origin feat/your-feature`
5. Submit a Pull Request

---

# 📄 License

This project is licensed under the [MIT License](LICENSE).
