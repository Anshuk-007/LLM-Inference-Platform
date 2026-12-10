# LLM Inference Performance Engineering Platform

An experimental platform for benchmarking, monitoring, and analyzing Large Language Model (LLM) inference performance.

The project investigates inference latency, throughput, streaming performance, concurrent requests, and GPU resource utilization using locally deployed language models.

## Project Overview

The objective is to understand how inference configurations and workloads affect LLM serving performance.

Current implementation focuses on:
- Sequential inference benchmarking
- Concurrent request benchmarking
- Streaming inference measurement
- Time to First Token (TTFT)
- Inter-chunk latency
- Individual and aggregate token throughput
- GPU resource monitoring

## Architecture

```text
Ubuntu (WSL2)
    |
    | Python Benchmark Client
    |
    | HTTP Requests
    v
Windows Ollama Server
    |
    v
llama.cpp Inference Backend
    |
    v
NVIDIA RTX 5060 Laptop GPU
```

## Hardware and Environment

| Component | Specification |
|---|---|
| GPU | NVIDIA RTX 5060 Laptop GPU |
| VRAM | 8 GB |
| System RAM | 16 GB |
| Operating System | Windows + WSL2 Ubuntu |
| Python | 3.12 |
| Inference Engine | Ollama |
| Backend | llama.cpp |
| Model | Qwen2.5 7B |
| Quantization | Q4_K_M |

## Project Structure

```text
llm-inference-platform/
│
├── benchmarks/
├── docs/
│   └── project_overview.md
│
├── experiments/
│
├── monitoring/
│
├── results/
│   ├── benchmark_results.csv
│   ├── gpu_metrics.csv
│   ├── streaming_results.csv
│   └── streaming_concurrent_results.csv
│
├── scripts/
│   ├── test_inference.py
│   ├── benchmark_sequential.py
│   ├── benchmark_concurrent.py
│   ├── benchmark_streaming.py
│   └── benchmark_streaming_concurrent.py
│
├── .gitignore
└── README.md
```

## Benchmark Results

### Single-Request Streaming

| Metric | Result |
|---|---:|
| TTFT | 286.6 ms |
| Total latency | 2.663 s |
| Generated tokens | 128 |
| Average inter-chunk latency | 18.7 ms |
| Generation throughput | 53.89 tokens/sec |

### Concurrent Streaming

Two simultaneous requests:

| Metric | Result |
|---|---:|
| Concurrent requests | 2 |
| Total generated tokens | 256 |
| Average request latency | ~2.82 s |
| Aggregate throughput | 90.62 tokens/sec |
| Average individual generation throughput | ~52 tokens/sec |

These are preliminary measurements from individual runs, not statistically validated performance claims.

## Running the Project

### 1. Clone the repository

```bash
git clone https://github.com/Anshuk-007/llm-inference-platform.git
cd llm-inference-platform
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the Ollama server

Ollama must be installed and running on the Windows host.

Configure the server to accept connections from WSL and ensure the required model is available.

### 5. Execute benchmarks

```bash
python scripts/benchmark_sequential.py
```

```bash
python scripts/benchmark_concurrent.py
```

```bash
python scripts/benchmark_streaming.py
```

```bash
python scripts/benchmark_streaming_concurrent.py
```

The benchmark scripts currently use the configured Ollama server address. Update the URL in the scripts if your environment uses a different address.

## Documentation

Detailed technical explanations, experimental configurations, benchmark observations, and implementation progress are maintained in:

`docs/project_overview.md`

## Current Development Status

- [x] Local inference environment
- [x] Sequential benchmarking
- [x] Concurrent benchmarking
- [x] Streaming inference
- [x] TTFT measurement
- [x] Inter-chunk latency measurement
- [x] Concurrent streaming measurements
- [x] CSV result storage
- [ ] Integrated GPU monitoring
- [ ] Automated performance analysis
- [ ] Prometheus and Grafana monitoring
- [ ] Additional inference engine comparisons

## Future Work

- Analyze GPU utilization alongside inference performance.
- Investigate request scheduling and batching.
- Study KV cache behavior and memory consumption.
- Explore quantization and inference optimization.
- Compare inference engines such as Ollama/llama.cpp and vLLM.
- Develop automated monitoring and visualization.

---

**Project Status:** Active Development
